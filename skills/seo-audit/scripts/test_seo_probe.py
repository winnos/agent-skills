"""End-to-end tests for seo_probe.py against a local HTTP server. Run: python3 test_seo_probe.py

No network and no test framework: a throwaway server on 127.0.0.1 plays a small site with the
failure modes the probe exists to catch.
"""

import http.server
import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo_probe  # noqa: E402

seo_probe.PAUSE = 0
FAILURES = []
SOFT_404 = {"on": False}
BODY_TEXT = "<p>" + ("Real content about the product, written for people. " * 20) + "</p>"
LINKS = "".join(f'<a href="/p{i}">p{i}</a>' for i in range(5))


def page(origin, title="Good page", head="", body=None, canonical="/good"):
    canon = f'<link rel="canonical" href="{origin}{canonical}">' if canonical else ""
    return (f'<!doctype html><html lang="en"><head><title>{title}</title>'
            f'<meta name="description" content="d">{canon}{head}</head>'
            f"<body><h1>{title}</h1>{body if body is not None else BODY_TEXT + LINKS}</body></html>")


class Site(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, status, body="", headers=None, ctype="text/html; charset=utf-8"):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        for k, v in (headers or []):
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # noqa: N802 - http.server API
        o = f"http://{self.headers['Host']}"
        p = self.path
        faq = '<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"FAQPage"},{"@type":"Organization"}]}</script>'
        routes = {
            "/good": lambda: self.send(200, page(o, head=faq)),
            "/noindex-meta": lambda: self.send(200, page(o, head='<meta name="robots" content="noindex,follow">', canonical="/noindex-meta")),
            "/noindex-header": lambda: self.send(200, page(o, canonical="/noindex-header"), [("X-Robots-Tag", "googlebot: noindex")]),
            "/other-bot-header": lambda: self.send(200, page(o, canonical="/other-bot-header"), [("X-Robots-Tag", "otherbot: noindex")]),
            "/directive-colon": lambda: self.send(200, page(o, canonical="/directive-colon"), [("X-Robots-Tag", "max-snippet: 20, noindex")]),
            "/two-headers": lambda: self.send(200, page(o, canonical="/two-headers"), [("X-Robots-Tag", "otherbot: nofollow"), ("X-Robots-Tag", "noindex")]),
            "/r1": lambda: self.send(301, "", [("Location", "/r2")]),
            "/r2": lambda: self.send(301, "", [("Location", "/good")]),
            "/loop1": lambda: self.send(302, "", [("Location", "/loop2")]),
            "/loop2": lambda: self.send(302, "", [("Location", "/loop1")]),
            "/blocked": lambda: self.send(200, page(o, head='<meta name="robots" content="noindex">', canonical="/blocked")),
            "/canon-redirect": lambda: self.send(200, page(o, canonical="/r1")),
            "/canon-in-body": lambda: self.send(200, page(o, canonical=None, body=f'<link rel="canonical" href="{o}/canon-in-body">' + BODY_TEXT + LINKS)),
            "/bad-json": lambda: self.send(200, page(o, canonical="/bad-json", head='<script type="application/ld+json">{"@type": "Product",}</script>')),
            "/thin": lambda: self.send(200, page(o, canonical="/thin", body='<div id="app"></div>')),
            "/broken-markup": lambda: self.send(200, page(o, canonical="/broken-markup", body="<div></span>" + BODY_TEXT + LINKS + "</div>")),
            "/robots.txt": lambda: self.send(200, f"User-agent: *\nDisallow: /blocked\nSitemap: {o}/sitemap.xml\n", ctype="text/plain"),
            "/sitemap.xml": lambda: self.send(200, f"<urlset><url><loc>{o}/good</loc></url><url><loc>{o}/r1</loc></url></urlset>", ctype="application/xml"),
        }
        if p in routes:
            return routes[p]()
        if SOFT_404["on"]:
            return self.send(200, page(o, title="Good page", canonical="/"))
        return self.send(404, "<html><head><title>Not found</title></head><body>nope</body></html>")


def run(server_origin, path, **kw):
    kw.setdefault("variants", False)
    kw.setdefault("sitemap_sample", 0)
    rep = seo_probe.probe(server_origin + path, **kw)
    return {r["id"]: r for r in rep["checks"]}, rep


def expect(name, rows, cid, status):
    got = rows.get(cid, {}).get("status")
    if got != status:
        FAILURES.append(f"{name}: {cid} = {got!r}, want {status!r} ({rows.get(cid, {}).get('detail')})")


def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    o = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        rows, _ = run(o, "/good")
        for cid, st in [("final_status", "pass"), ("redirects", "pass"), ("noindex", "pass"),
                        ("robots_googlebot", "pass"), ("canonical", "pass"), ("raw_content", "pass"),
                        ("jsonld_parse", "pass"), ("jsonld_faqpage", "info"), ("soft_404", "pass"),
                        ("core_web_vitals", "not_checked"), ("canonical_rendered", "not_checked")]:
            expect("good page", rows, cid, st)

        rows, _ = run(o, "/noindex-meta")
        expect("meta noindex", rows, "noindex", "fail")
        rows, _ = run(o, "/noindex-header")
        expect("googlebot header noindex", rows, "noindex", "fail")
        rows, _ = run(o, "/other-bot-header")
        expect("other bot header ignored", rows, "noindex", "pass")
        rows, _ = run(o, "/directive-colon")
        expect("directive with colon applies to all", rows, "noindex", "fail")
        rows, _ = run(o, "/two-headers")
        expect("every X-Robots-Tag header read", rows, "noindex", "fail")

        rows, rep = run(o, "/r1")
        expect("two hops", rows, "redirects", "warn")
        expect("two hops final", rows, "final_status", "pass")
        if rep.get("final_url") != o + "/good":
            FAILURES.append(f"redirect final url {rep.get('final_url')}")
        rows, _ = run(o, "/loop1")
        expect("loop", rows, "redirects", "fail")

        rows, _ = run(o, "/blocked")
        expect("robots blocks", rows, "robots_googlebot", "fail")
        expect("noindex behind disallow", rows, "noindex_unreadable", "warn")

        rows, _ = run(o, "/canon-redirect")
        expect("canonical to a redirect", rows, "canonical", "fail")
        rows, _ = run(o, "/canon-in-body")
        expect("canonical in body", rows, "canonical_in_head", "fail")
        rows, _ = run(o, "/bad-json")
        expect("bad json-ld", rows, "jsonld_parse", "fail")
        rows, _ = run(o, "/thin")
        expect("js shell", rows, "raw_content", "warn")
        rows, _ = run(o, "/broken-markup")
        expect("unmatched end tag keeps counting text", rows, "raw_content", "pass")

        rows, _ = run(o, "/good", sitemap_sample=5)
        expect("sitemap lists a redirect", rows, "sitemap", "fail")
        rows, _ = run(o, "/good", variants=True)
        expect("localhost variants", rows, "host_variants", "not_checked")

        SOFT_404["on"] = True
        rows, _ = run(o, "/good")
        expect("catch-all 200", rows, "soft_404", "fail")
        SOFT_404["on"] = False

        rows, _ = run("http://127.0.0.1:9", "/")
        expect("unreachable is not a pass", rows, "final_status", "not_checked")
    finally:
        srv.shutdown()

    if FAILURES:
        print("FAIL")
        for f in FAILURES:
            print(" -", f)
        sys.exit(1)
    print("ok: seo_probe")


if __name__ == "__main__":
    main()
