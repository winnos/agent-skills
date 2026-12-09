"""Tests for crawler_access.py against a local HTTP server. Run: python3 test_crawler_access.py"""

import http.server
import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crawler_access  # noqa: E402

FAILURES = []
STATE = {"robots": "", "robots_status": 200, "page_headers": [], "page": ""}


class Site(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):  # noqa: N802
        if self.path == "/robots.txt":
            status, body, headers = STATE["robots_status"], STATE["robots"], []
        else:
            status, body, headers = 200, STATE["page"], STATE["page_headers"]
        data = body.encode()
        self.send_response(status)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def verdicts(rep):
    return {r["token"]: r["verdict"] for r in rep["crawlers"]}


def expect(name, got, want):
    if got != want:
        FAILURES.append(f"{name}: got {got!r}, want {want!r}")


def main():
    crawler_access.time.sleep = lambda s: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/pricing"
    try:
        # The common, correct policy: search and user agents allowed, training opted out.
        STATE.update(robots="User-agent: *\nAllow: /\n\nUser-agent: GPTBot\nUser-agent: ClaudeBot\n"
                            "User-agent: CCBot\nDisallow: /\n\nUser-agent: Google-Extended\nDisallow: /\n",
                     page="<html><head><title>t</title></head><body><p>" + "words " * 100 + "</p></body></html>")
        v = verdicts(crawler_access.check(url))
        expect("search bot allowed", v["OAI-SearchBot"], "pass")
        expect("claude search allowed", v["Claude-SearchBot"], "pass")
        expect("training opt-out is a choice, not a failure", v["GPTBot"], "owner choice: blocked")
        expect("grouped training bot", v["CCBot"], "owner choice: blocked")
        expect("google-extended is a control", v["Google-Extended"], "opted out")
        expect("googlebot unaffected by google-extended", v["Googlebot"], "pass")

        # A blanket block with only Googlebot allowed silently removes Bing (and Copilot) and every AI search.
        STATE["robots"] = "User-agent: *\nDisallow: /\n\nUser-agent: Googlebot\nAllow: /\n"
        v = verdicts(crawler_access.check(url))
        expect("bing removed", v["Bingbot"], "fail")
        expect("chatgpt search removed", v["OAI-SearchBot"], "fail")
        expect("googlebot kept", v["Googlebot"], "pass")

        # Blocking only GPTBot must not be reported as losing ChatGPT search.
        STATE["robots"] = "User-agent: GPTBot\nDisallow: /\n"
        v = verdicts(crawler_access.check(url))
        expect("gptbot block does not touch search", v["OAI-SearchBot"], "pass")

        # robots.txt answering 503 means disallow everything.
        STATE.update(robots_status=503)
        v = verdicts(crawler_access.check(url))
        expect("5xx robots blocks search", v["OAI-SearchBot"], "fail")
        STATE.update(robots_status=404)
        v = verdicts(crawler_access.check(url))
        expect("404 robots allows", v["OAI-SearchBot"], "pass")
        STATE.update(robots_status=200)

        # Page controls: header nosnippet, max-snippet, data-nosnippet, JS shell.
        STATE.update(robots="", page_headers=[("X-Robots-Tag", "max-snippet: 50"), ("X-Robots-Tag", "nosnippet")],
                     page='<html><head><meta name="robots" content="noindex"></head><body><div id="app" data-nosnippet></div></body></html>')
        pg = crawler_access.check(url)["page"]
        expect("nosnippet from second header", pg["nosnippet"], True)
        expect("max-snippet read", pg["max_snippet"], "50")
        expect("noindex from meta", pg["noindex"], True)
        expect("data-nosnippet counted", pg["data_nosnippet_elements"], 1)
        expect("js shell has no raw text", pg["raw_text_chars"], 0)

        STATE.update(robots="# BEGIN Cloudflare Managed content\nUser-agent: GPTBot\nDisallow: /\n", page_headers=[])
        expect("cloudflare block flagged", crawler_access.check(url)["robots"]["cloudflare_managed_block"], True)
    finally:
        srv.shutdown()
    if FAILURES:
        print("FAIL")
        for f in FAILURES:
            print(" -", f)
        sys.exit(1)
    print("ok: crawler_access")


if __name__ == "__main__":
    main()
