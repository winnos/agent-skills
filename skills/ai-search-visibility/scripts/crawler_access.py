"""Which AI and search crawlers may reach a page, and which AI-answer controls the page sets.

Standard library only. Usage:

    python3 crawler_access.py https://www.example.com/pricing          # readable table
    python3 crawler_access.py https://www.example.com/pricing --json

Reads robots.txt once and the page once, with an honest user agent. It never impersonates a
crawler: a spoofed user agent from your own IP is not the real bot, and firewalls that verify
crawler IPs treat it differently. So this reports what robots.txt and the page SAY. Whether a
CDN or firewall lets the real crawler through is reported as not checked, with where to look.

Every token is classified by what its operator documents it for:
  search    - fetches pages to show and cite them in answers; blocking it removes the site there
  user      - fetches a page because a user asked; may not follow robots.txt
  training  - collects content for model training; blocking it does not remove citations
  control   - not a crawler; a robots.txt token read by another crawler
A blocked search or user token is a finding. A blocked training token is the owner's choice and
is reported as such, never as a defect.
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robots_rules  # noqa: E402

USER_AGENT = "ai-visibility-check/1.0 (site owner audit; standard-library urllib)"
TIMEOUT = 15

# Operator documentation checked 2026-12-07; see references/ai-crawlers.md for the sources.
TOKENS = [
    ("Googlebot", "Google", "search", "Google Search, including AI Overviews and AI Mode"),
    ("Google-Extended", "Google", "control", "Gemini training and grounding outside Search; no effect on Search or AI Overviews"),
    ("Bingbot", "Microsoft", "search", "Bing index, which Copilot answers draw on"),
    ("OAI-SearchBot", "OpenAI", "search", "ChatGPT search; disallowed sites are not shown in ChatGPT search answers"),
    ("ChatGPT-User", "OpenAI", "user", "fetches for a ChatGPT user; robots.txt may not apply"),
    ("GPTBot", "OpenAI", "training", "content that may be used to train OpenAI models"),
    ("Claude-SearchBot", "Anthropic", "search", "Claude search index"),
    ("Claude-User", "Anthropic", "user", "fetches for a Claude user"),
    ("ClaudeBot", "Anthropic", "training", "Anthropic model training"),
    ("PerplexityBot", "Perplexity", "search", "Perplexity search index"),
    ("Perplexity-User", "Perplexity", "user", "fetches for a Perplexity user; generally ignores robots.txt"),
    ("Applebot", "Apple", "search", "Siri and Spotlight search"),
    ("Applebot-Extended", "Apple", "control", "opt-out of Apple model training only"),
    ("CCBot", "Common Crawl", "training", "public crawl dataset widely used for training"),
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Cache-Control": "no-cache"})
    try:
        resp = urllib.request.urlopen(req, timeout=TIMEOUT)
    except urllib.error.HTTPError as err:
        resp = err
    except (urllib.error.URLError, OSError, ValueError) as err:
        return None, {}, b"", str(err)
    body = resp.read(5 * 1024 * 1024)
    headers = {k.lower(): v for k, v in resp.headers.items()}
    headers["x-robots-tag"] = resp.headers.get_all("X-Robots-Tag") or []
    return resp.status if hasattr(resp, "status") else resp.code, headers, body, None


def page_controls(html, headers):
    """Snippet controls that decide what Google's AI features may use from this page."""
    metas = re.findall(r'<meta\b[^>]*\bname\s*=\s*["\']?(robots|googlebot)["\']?[^>]*>', html, re.I)
    contents = []
    for tag in re.findall(r'<meta\b[^>]*\bname\s*=\s*["\']?(?:robots|googlebot)["\']?[^>]*>', html, re.I):
        m = re.search(r'content\s*=\s*["\']([^"\']*)', tag, re.I)
        if m:
            contents.append(m.group(1))
    directives = " ".join(contents + headers.get("x-robots-tag", [])).lower()
    found = {
        "noindex": bool(re.search(r"\b(noindex|none)\b", directives)),
        "nosnippet": "nosnippet" in directives,
        "max_snippet": (re.search(r"max-snippet\s*:\s*(-?\d+)", directives) or [None, None])[1],
        "data_nosnippet_elements": len(re.findall(r"\bdata-nosnippet\b", html, re.I)),
        "robots_meta_tags": len(metas),
    }
    text = re.sub(r"(?is)<(script|style|template|noscript|head)\b.*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    found["raw_text_chars"] = len("".join(text.split()))
    return found


def check(url):
    parts = urllib.parse.urlsplit(url)
    origin = f"{parts.scheme}://{parts.netloc}"
    path = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
    r_status, _, r_body, r_err = fetch(origin + "/robots.txt")
    robots_text = r_body.decode("utf-8", errors="replace") if r_status == 200 else ""
    time.sleep(0.5)
    p_status, p_headers, p_body, p_err = fetch(url)

    rows = []
    for token, operator, purpose, what in TOKENS:
        d_page = robots_rules.evaluate(r_status, robots_text, token, path)
        d_home = robots_rules.evaluate(r_status, robots_text, token, "/")
        blocked = not d_page["allowed"]
        if purpose in ("search", "user"):
            verdict = "fail" if blocked else "pass"
        elif purpose == "training":
            verdict = "owner choice: blocked" if blocked else "owner choice: allowed"
        else:
            verdict = "opted out" if blocked else "not opted out"
        rows.append({"token": token, "operator": operator, "purpose": purpose, "what": what,
                     "page_allowed": d_page["allowed"], "home_allowed": d_home["allowed"],
                     "group": d_page["group"], "rule": d_page["rule"], "verdict": verdict})

    report = {
        "url": url,
        "robots": {"status": r_status, "error": r_err, "policy": robots_rules.status_policy(r_status),
                   "cloudflare_managed_block": robots_rules.cloudflare_managed(robots_text),
                   "sitemaps": robots_rules.parse(robots_text)[1]},
        "page": {"status": p_status, "error": p_err},
        "crawlers": rows,
        "not_checked": [
            "Whether a CDN or firewall lets the real crawlers through. Check the provider's bot settings "
            "(Cloudflare AI Crawl Control when the response has cf-ray; Vercel firewall when it has "
            "x-vercel-id) and the server logs for each crawler's verified requests.",
            "Google's Search Console 'Search generative AI' setting (Settings > Search generative AI), which "
            "can exclude the whole property from AI Overviews and AI Mode. Only the owner can see it.",
        ],
    }
    if p_status == 200:
        report["page"].update(page_controls(p_body.decode("utf-8", errors="replace"), p_headers))
        for header in ("cf-ray", "x-vercel-id", "server"):
            if header in p_headers:
                report["page"].setdefault("edge", {})[header] = p_headers[header]
    return report


def summarise(rep):
    out = [f"{rep['url']}", f"robots.txt: {rep['robots']['status'] or rep['robots']['error']} "
           f"({rep['robots']['policy']})"
           + ("  [Cloudflare managed block present]" if rep["robots"]["cloudflare_managed_block"] else "")]
    for purpose in ("search", "user", "training", "control"):
        out.append(f"\n{purpose}:")
        for r in (x for x in rep["crawlers"] if x["purpose"] == purpose):
            rule = f"  {r['rule']}" if r["rule"] else ""
            out.append(f"  {r['verdict']:<22} {r['token']:<18} group={r['group']}{rule}")
    pg = rep["page"]
    out.append(f"\npage: {pg.get('status') or pg.get('error')}")
    if pg.get("status") == 200:
        out.append(f"  noindex={pg['noindex']} nosnippet={pg['nosnippet']} max-snippet={pg['max_snippet']} "
                   f"data-nosnippet elements={pg['data_nosnippet_elements']} raw text chars={pg['raw_text_chars']}")
    for note in rep["not_checked"]:
        out.append(f"not checked: {note}")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("url")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if not args.url.startswith(("http://", "https://")):
        ap.error("give a full URL starting with http:// or https://")
    rep = check(args.url)
    print(json.dumps(rep, indent=1) if args.json else summarise(rep))
    return 1 if any(r["verdict"] == "fail" for r in rep["crawlers"]) else 0


if __name__ == "__main__":
    sys.exit(main())
