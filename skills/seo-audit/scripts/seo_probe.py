"""Deterministic SEO checks for one URL on a site you are allowed to audit.

Standard library only. Usage:

    python3 seo_probe.py https://www.example.com/some/page            # readable summary
    python3 seo_probe.py https://www.example.com/some/page --json     # full evidence as JSON
    python3 seo_probe.py URL --sitemap-sample 0                       # skip sitemap sampling

What it does, in dependency order: redirect chain and final status -> noindex (meta and header)
-> robots.txt decision for Googlebot and Bingbot -> canonical -> raw-HTML content and links ->
structured data that parses -> hreflang -> soft-404 probe -> host variants -> sitemap sample.

Each check ends as pass, fail, warn, info or not_checked. A check that could not run is
`not_checked` with the reason, never a pass. `review: true` marks a result that needs judgement:
the script reports what it saw, the agent decides what it means.

Politeness: one honest user agent, no crawler impersonation, no cache-busting query strings,
about two requests a second, bounded request count.
"""

import argparse
import html.parser
import json
import os
import random
import re
import string
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robots_rules  # noqa: E402

USER_AGENT = "seo-audit-probe/1.0 (site owner audit; standard-library urllib)"
MAX_BODY = 5 * 1024 * 1024
TIMEOUT = 15
PAUSE = 0.5
# Types Google no longer shows as rich results. Valid markup is not a defect; it just earns nothing
# in Search. Checked against developers.google.com/search/updates on 2026-12-07.
NO_RICH_RESULT = {
    "FAQPage": "FAQ rich results stopped showing in Google Search on 2026-05-07",
    "HowTo": "HowTo rich results were removed in 2023",
}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def fetch_once(url):
    """GET one URL without following redirects. Returns dict(status, headers, body, error)."""
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        # Ask caches for a fresh copy without changing the URL under test.
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
    })
    time.sleep(PAUSE)
    try:
        resp = _OPENER.open(req, timeout=TIMEOUT)
    except urllib.error.HTTPError as err:
        resp = err
    except (urllib.error.URLError, OSError, ValueError) as err:
        return {"status": None, "headers": {}, "body": b"", "error": str(err)}
    try:
        body = resp.read(MAX_BODY + 1)
    except Exception:  # noqa: BLE001 - a broken body is still evidence of the status
        body = b""
    headers = {k.lower(): v for k, v in resp.headers.items()}
    # A header that may repeat (X-Robots-Tag per bot) must keep every value, not the last one.
    headers["x-robots-tag"] = resp.headers.get_all("X-Robots-Tag") or []
    if not headers["x-robots-tag"]:
        del headers["x-robots-tag"]
    return {"status": resp.status if hasattr(resp, "status") else resp.code,
            "headers": headers, "body": body[:MAX_BODY], "error": None,
            "truncated": len(body) > MAX_BODY}


def follow(url, max_hops=10):
    """Follow redirects by hand, recording each hop. Returns (hops, final_response)."""
    hops, seen = [], set()
    current = url
    for _ in range(max_hops + 1):
        resp = fetch_once(current)
        hop = {"url": current, "status": resp["status"], "error": resp["error"]}
        for h in ("location", "x-robots-tag", "age", "x-cache", "cf-cache-status", "link"):
            if h in resp["headers"]:
                hop[h] = resp["headers"][h]
        hops.append(hop)
        status = resp["status"]
        if status in (301, 302, 303, 307, 308) and "location" in resp["headers"]:
            nxt = urllib.parse.urljoin(current, resp["headers"]["location"])
            if nxt in seen:
                hop["loop"] = True
                return hops, resp
            seen.add(current)
            current = nxt
            continue
        return hops, resp
    return hops, resp


class PageParser(html.parser.HTMLParser):
    """Collects the head signals and raw visible text an indexer reads without running scripts."""

    SKIP_TEXT = {"script", "style", "template", "noscript", "head", "title"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = None
        self.meta_robots = []          # (name, content)
        self.description = None
        self.canonicals = []           # (href, in_head)
        self.alternates = []           # (hreflang, href)
        self.h1 = []
        self.lang = None
        self.jsonld = []
        self.links = 0
        self.data_nosnippet = 0
        self.text_chars = 0
        self._stack = []
        self._in_head = False
        self._capture = None
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html" and a.get("lang"):
            self.lang = a["lang"]
        if tag == "head":
            self._in_head = True
        if tag == "body":
            self._in_head = False
        if "data-nosnippet" in a:
            self.data_nosnippet += 1
        if tag == "meta":
            name = a.get("name", "").lower()
            if name in ("robots", "googlebot", "bingbot"):
                self.meta_robots.append((name, a.get("content", "")))
            elif name == "description":
                self.description = a.get("content", "")
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonicals.append((a.get("href", ""), self._in_head))
            if "alternate" in rel and a.get("hreflang"):
                self.alternates.append((a["hreflang"], a.get("href", "")))
        elif tag == "a" and a.get("href") and not a["href"].startswith(("javascript:", "#")):
            self.links += 1
        if tag in ("title", "h1") or (tag == "script" and a.get("type", "").lower() == "application/ld+json"):
            self._capture, self._buf = tag if tag != "script" else "jsonld", []
        if tag not in ("meta", "link", "br", "img", "input", "hr", "source", "wbr"):
            self._stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "head":
            self._in_head = False
        if self._capture and (tag == self._capture or (self._capture == "jsonld" and tag == "script")):
            text = "".join(self._buf).strip()
            if self._capture != "jsonld":
                text = " ".join(text.split())
            if self._capture == "title" and self.title is None:
                self.title = text
            elif self._capture == "h1":
                self.h1.append(text)
            elif self._capture == "jsonld":
                self.jsonld.append(text)
            self._capture = None
        if tag in self._stack:  # an unmatched end tag must not empty the stack
            while self._stack[-1] != tag:
                self._stack.pop()
            self._stack.pop()

    def handle_data(self, data):
        if self._capture:
            self._buf.append(data)
        if not any(t in self.SKIP_TEXT for t in self._stack) and not self._in_head:
            self.text_chars += len(data.strip())


def parse_page(body):
    p = PageParser()
    try:
        p.feed(body.decode("utf-8", errors="replace"))
    except Exception as err:  # noqa: BLE001 - malformed HTML still yields partial evidence
        p.error = str(err)
    return p


def jsonld_types(blocks):
    """Return (types, errors). Walks @graph and nested objects for every @type."""
    types, errors = [], []

    def walk(node):
        if isinstance(node, dict):
            t = node.get("@type")
            if isinstance(t, str):
                types.append(t)
            elif isinstance(t, list):
                types.extend(x for x in t if isinstance(x, str))
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    for i, raw in enumerate(blocks):
        try:
            walk(json.loads(raw))
        except ValueError as err:
            errors.append(f"block {i + 1}: {err}")
    return types, errors


def noindex_sources(page, headers):
    """Directives that keep this page out of Google's index, with where each came from."""
    found = []
    for name, content in page.meta_robots:
        if name in ("robots", "googlebot") and re.search(r"\b(noindex|none)\b", content, re.I):
            found.append(f'<meta name="{name}" content="{content}">')
    for value in headers.get("x-robots-tag", []):
        bot, rules = xrt_target(value)
        if bot in (None, "googlebot") and re.search(r"\b(noindex|none)\b", rules, re.I):
            found.append(f"X-Robots-Tag: {value}")
    return found


DIRECTIVES = {"all", "noindex", "nofollow", "none", "noarchive", "nosnippet", "notranslate", "noimageindex",
              "indexifembedded", "max-snippet", "max-image-preview", "max-video-preview", "unavailable_after"}


def xrt_target(value):
    """Split one X-Robots-Tag value into (bot or None for every bot, directives).

    'googlebot: noindex' targets googlebot; 'noindex, max-snippet: 20' targets every bot, because
    the text before the first colon is a directive name, not a user agent.
    """
    m = re.match(r"\s*([A-Za-z][\w-]*)\s*:\s*(.*)$", value)
    if m and m.group(1).lower() not in DIRECTIVES:
        return m.group(1).lower(), m.group(2)
    return None, value


def check(results, cid, status, detail, review=False, **evidence):
    row = {"id": cid, "status": status, "detail": detail}
    if review:
        row["review"] = True
    if evidence:
        row["evidence"] = evidence
    results.append(row)


def origin_of(url):
    parts = urllib.parse.urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}"


def path_of(url):
    parts = urllib.parse.urlsplit(url)
    return (parts.path or "/") + (f"?{parts.query}" if parts.query else "")


def probe(url, sitemap_sample=10, variants=True):
    results = []
    hops, final = follow(url)
    final_url = hops[-1]["url"]
    status = final["status"]
    evidence = {"hops": hops}

    # 1. Reachability and redirects.
    if status is None:
        check(results, "final_status", "not_checked", f"could not fetch: {final['error']}")
        return {"url": url, "checks": results, "evidence": evidence}
    redirects = len(hops) - 1
    if hops[-1].get("loop"):
        check(results, "redirects", "fail", "redirect loop", chain=[h["url"] for h in hops])
    elif redirects > 1:
        check(results, "redirects", "warn", f"{redirects} redirect hops; one hop is the target",
              chain=[f"{h['status']} {h['url']}" for h in hops])
    elif redirects == 1:
        check(results, "redirects", "info", f"one {hops[0]['status']} hop to {final_url}")
    else:
        check(results, "redirects", "pass", "no redirect")
    if status == 200:
        check(results, "final_status", "pass", "200")
    else:
        check(results, "final_status", "fail", f"final status {status}; Google may not render non-200 pages")
    cache = {k: hops[-1][k] for k in ("age", "x-cache", "cf-cache-status") if k in hops[-1]}
    if cache.get("cf-cache-status", "").upper() == "HIT" or "hit" in cache.get("x-cache", "").lower() or cache.get("age"):
        check(results, "cache", "info", "served from a cache; if a fix was just deployed this copy may predate it",
              review=True, **cache)

    page = parse_page(final["body"])
    headers = final["headers"]

    # 2. Indexability.
    ni = noindex_sources(page, headers)
    if ni:
        check(results, "noindex", "fail", "page carries noindex for Google", sources=ni)
    else:
        check(results, "noindex", "pass", "no noindex in meta robots or X-Robots-Tag")

    robots = fetch_once(origin_of(final_url) + "/robots.txt")
    robots_text = robots["body"].decode("utf-8", errors="replace") if robots["status"] == 200 else ""
    evidence["robots_status"] = robots["status"]
    if robots_rules.cloudflare_managed(robots_text):
        check(results, "robots_cloudflare_managed", "info",
              "robots.txt contains Cloudflare's managed block, which the site owner may never have written",
              review=True)
    for agent in ("Googlebot", "Bingbot"):
        d = robots_rules.evaluate(robots["status"], robots_text, agent, path_of(final_url))
        if d["allowed"]:
            check(results, f"robots_{agent.lower()}", "pass", f"{agent} may crawl {d['path']}",
                  group=d["group"], rule=d["rule"], policy=d["policy"])
        else:
            why = d["rule"] or f"robots.txt answered {robots['status']} ({d['policy']})"
            check(results, f"robots_{agent.lower()}", "fail", f"{agent} is blocked from {d['path']}: {why}",
                  group=d["group"], policy=d["policy"])
    if ni and not robots_rules.evaluate(robots["status"], robots_text, "Googlebot", path_of(final_url))["allowed"]:
        check(results, "noindex_unreadable", "warn",
              "noindex sits behind a robots.txt disallow, so Google never reads it and the URL can stay indexed")

    # 3. Canonical.
    canon = page.canonicals
    header_canon = re.findall(r'<([^>]+)>\s*;\s*rel="?canonical"?', headers.get("link", ""), re.I)
    if not canon and not header_canon:
        check(results, "canonical", "warn", "no canonical declared; Google will choose one itself")
    elif len(set(c[0] for c in canon) | set(header_canon)) > 1:
        check(results, "canonical", "fail", "more than one canonical target",
              html=[c[0] for c in canon], header=header_canon)
    else:
        target = urllib.parse.urljoin(final_url, (canon[0][0] if canon else header_canon[0]))
        if canon and not canon[0][1]:
            check(results, "canonical_in_head", "fail", "rel=canonical is outside <head> and is ignored there")
        if target.rstrip("/") == final_url.rstrip("/"):
            check(results, "canonical", "pass", "self-referencing", target=target)
        else:
            t_hops, t_final = follow(target, max_hops=3)
            ok = len(t_hops) == 1 and t_final["status"] == 200
            check(results, "canonical", "info" if ok else "fail",
                  f"points to another URL ({target}); that URL "
                  + ("returns 200 without redirect" if ok else f"returns {t_final['status']} after {len(t_hops) - 1} hops"),
                  review=ok, target=target)
        check(results, "canonical_rendered", "not_checked",
              "raw HTML only; compare with the rendered DOM (URL Inspection or a headless browser). "
              "Google wants the same canonical in both, or none in the raw HTML")

    # 4. Content and links in the raw HTML (what non-rendering fetchers see).
    if page.text_chars < 500 or page.links < 3:
        check(results, "raw_content", "warn",
              f"raw HTML has {page.text_chars} visible text characters and {page.links} links; "
              "content may depend on JavaScript", review=True)
    else:
        check(results, "raw_content", "pass", f"{page.text_chars} visible text characters, {page.links} links in raw HTML")
    check(results, "title", "pass" if page.title else "fail",
          f"title: {page.title!r}" if page.title else "no <title>")
    check(results, "h1", "pass" if len(page.h1) == 1 else ("warn" if not page.h1 else "info"),
          f"{len(page.h1)} h1" + (f": {page.h1[0][:80]!r}" if page.h1 else ""))
    check(results, "description", "pass" if page.description else "info",
          "meta description present" if page.description else "no meta description (affects snippets, not ranking)")

    # 5. Structured data.
    types, errors = jsonld_types(page.jsonld)
    if errors:
        check(results, "jsonld_parse", "fail", "JSON-LD that does not parse", errors=errors)
    elif page.jsonld:
        check(results, "jsonld_parse", "pass", f"{len(page.jsonld)} JSON-LD block(s)", types=sorted(set(types)))
    else:
        check(results, "jsonld_parse", "info",
              "no JSON-LD in the raw HTML; a CMS may inject it client-side, so check the rendered page "
              "before reporting it missing")
    for t in sorted(set(types) & set(NO_RICH_RESULT)):
        check(results, f"jsonld_{t.lower()}", "info", f"{t}: {NO_RICH_RESULT[t]}. Not a defect; earns no rich result")

    # 6. hreflang.
    if page.alternates:
        hrefs = [urllib.parse.urljoin(final_url, h) for _, h in page.alternates]
        self_ref = any(h.rstrip("/") == final_url.rstrip("/") for h in hrefs)
        bad = [c for c, _ in page.alternates
               if c.lower() != "x-default" and not re.fullmatch(r"[a-z]{2,3}(-[A-Za-z]{4})?(-([A-Za-z]{2}|\d{3}))?", c)]
        check(results, "hreflang", "pass" if self_ref and not bad else "fail",
              f"{len(hrefs)} alternates; self-reference {'present' if self_ref else 'missing'}"
              + (f"; invalid codes {bad}" if bad else ""), review=True)

    # 7. Soft 404: a URL that cannot exist must not answer 200.
    junk = "".join(random.choices(string.ascii_lowercase + string.digits, k=10))
    miss_hops, miss = follow(f"{origin_of(final_url)}/seo-probe-missing-{junk}", max_hops=3)
    if miss["status"] is None:
        check(results, "soft_404", "not_checked", f"probe failed: {miss['error']}")
    elif miss["status"] in (404, 410):
        check(results, "soft_404", "pass", f"unknown path returns {miss['status']}")
    else:
        mp = parse_page(miss["body"])
        same = mp.title and mp.title == page.title
        check(results, "soft_404", "fail",
              f"unknown path returns {miss['status']} after {len(miss_hops) - 1} hops"
              + ("; same title as this page" if same else ""), review=True)

    # 8. Host variants: http/https x apex/www should all land on one URL in one hop.
    if variants:
        host = urllib.parse.urlsplit(final_url).hostname or ""
        apex = host[4:] if host.startswith("www.") else host
        if re.fullmatch(r"[\d.]+|localhost|\[.*\]", apex) or "." not in apex:
            check(results, "host_variants", "not_checked", "not a public hostname")
        else:
            ends, rows, most_hops, dead = set(), [], 0, []
            for scheme in ("http", "https"):
                for h in (apex, "www." + apex):
                    v_hops, v_final = follow(f"{scheme}://{h}/", max_hops=5)
                    n = len(v_hops) - 1
                    rows.append(f"{scheme}://{h}/ -> {v_hops[-1]['url']} "
                                f"({v_final['status'] or v_final['error']}, {n} hops)")
                    if v_final["status"] == 200:
                        ends.add(v_hops[-1]["url"])
                        most_hops = max(most_hops, n)
                    elif v_final["status"] is not None:
                        dead.append(f"{scheme}://{h}/")
            if len(ends) > 1:
                # Two hosts both serving the page is duplication, not a missing redirect.
                check(results, "host_variants", "fail", f"{len(ends)} different URLs serve the home page",
                      variants=rows)
            elif dead:
                check(results, "host_variants", "warn",
                      f"{', '.join(dead)} answers an error instead of redirecting to the canonical host",
                      review=True, variants=rows)
            elif most_hops > 1:
                # Some hosts force HTTPS before the host redirect (two hops); still worth collapsing.
                check(results, "host_variants", "warn", f"one end URL, but up to {most_hops} hops",
                      review=True, variants=rows)
            else:
                check(results, "host_variants", "pass" if ends else "not_checked",
                      "all variants end on one URL in at most one hop" if ends else "no variant answered",
                      variants=rows)

    # 9. Sitemap: listed URLs should be canonical 200s with no redirect.
    _, sitemaps = robots_rules.parse(robots_text)
    sitemap_url = sitemaps[0] if sitemaps else origin_of(final_url) + "/sitemap.xml"
    if sitemap_sample:
        sm = fetch_once(sitemap_url)
        if sm["status"] != 200:
            check(results, "sitemap", "not_checked" if sm["status"] is None else "warn",
                  f"{sitemap_url} answered {sm['status'] or sm['error']}")
        else:
            locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sm["body"].decode("utf-8", errors="replace"))
            is_index = b"<sitemapindex" in sm["body"][:2000]
            if is_index:
                check(results, "sitemap", "info", f"sitemap index with {len(locs)} child sitemaps; "
                      "sample a child sitemap directly", review=True, url=sitemap_url)
            else:
                sample = locs[:sitemap_sample]
                bad = []
                for loc in sample:
                    r = fetch_once(loc)
                    if r["status"] != 200:
                        bad.append(f"{r['status']} {loc}")
                check(results, "sitemap", "pass" if not bad else "fail",
                      f"{len(sample) - len(bad)} of {len(sample)} sampled URLs return 200 without redirect "
                      f"({len(locs)} listed)", url=sitemap_url, failing=bad)

    check(results, "core_web_vitals", "not_checked",
          "needs field data: CrUX API or PageSpeed Insights (LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1 at p75)")
    return {"url": url, "final_url": final_url, "checks": results, "evidence": evidence}


def summarise(report):
    order = {"fail": 0, "warn": 1, "not_checked": 2, "info": 3, "pass": 4}
    lines = [f"{report['url']}  ->  {report.get('final_url', '?')}"]
    for row in sorted(report["checks"], key=lambda r: order.get(r["status"], 9)):
        flag = " (review)" if row.get("review") else ""
        lines.append(f"  {row['status']:<11} {row['id']:<26} {row['detail']}{flag}")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("url")
    ap.add_argument("--json", action="store_true", help="print the full report as JSON")
    ap.add_argument("--sitemap-sample", type=int, default=10, help="sitemap URLs to fetch (0 skips)")
    ap.add_argument("--no-variants", action="store_true", help="skip the http/https x www checks")
    args = ap.parse_args(argv)
    if not args.url.startswith(("http://", "https://")):
        ap.error("give a full URL starting with http:// or https://")
    report = probe(args.url, sitemap_sample=args.sitemap_sample, variants=not args.no_variants)
    print(json.dumps(report, indent=1, default=str) if args.json else summarise(report))
    return 1 if any(r["status"] == "fail" for r in report["checks"]) else 0


if __name__ == "__main__":
    sys.exit(main())
