"""Tests for robots_rules.py. Run: python3 test_robots_rules.py (no framework needed)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robots_rules as rr  # noqa: E402

FAILURES = []


def check(name, got, want):
    if got != want:
        FAILURES.append(f"{name}: got {got!r}, want {want!r}")


def allowed(text, agent, path):
    return rr.evaluate(200, text, agent, path)["allowed"]


# A named group replaces '*' entirely: the '*' disallow does not reach GPTBot.
NAMED = """
User-agent: *
Disallow: /private/

User-agent: GPTBot
Disallow: /
"""
check("star rule applies to an unnamed agent", allowed(NAMED, "OAI-SearchBot", "/private/x"), False)
check("star rule allows elsewhere", allowed(NAMED, "OAI-SearchBot", "/blog"), True)
check("named group wins for GPTBot", allowed(NAMED, "GPTBot", "/blog"), False)
check("named group does not inherit star allow", rr.evaluate(200, NAMED, "gptbot", "/x")["group"], "gptbot")

# A '*' allow-all does not reach a bot that has its own disallow, and vice versa.
STAR_ONLY_RULE = """
User-agent: ClaudeBot
Allow: /

User-agent: *
Disallow: /admin
"""
check("named allow ignores star disallow", allowed(STAR_ONLY_RULE, "ClaudeBot", "/admin"), True)

# Consecutive user-agent lines form one group (the bug in several audited repos).
GROUPED = """
User-agent: GPTBot
User-agent: ClaudeBot
User-agent: CCBot
Disallow: /
"""
for bot in ("GPTBot", "ClaudeBot", "CCBot"):
    check(f"grouped agent {bot} disallowed", allowed(GROUPED, bot, "/page"), False)
check("agent outside the group allowed", allowed(GROUPED, "OAI-SearchBot", "/page"), True)

# Case-insensitive agent match.
check("case-insensitive agent", allowed("User-agent: gptbot\nDisallow: /\n", "GPTBot", "/"), False)

# Longest match wins; ties go to Allow.
LONGEST = """
User-agent: *
Disallow: /shop
Allow: /shop/public
Disallow: /a
Allow: /a
"""
check("longer allow beats shorter disallow", allowed(LONGEST, "Googlebot", "/shop/public/item"), True)
check("disallow where no longer allow", allowed(LONGEST, "Googlebot", "/shop/cart"), False)
check("tie goes to allow", allowed(LONGEST, "Googlebot", "/a"), True)

# Wildcards and end anchors.
WILD = """
User-agent: *
Disallow: /*.pdf$
Disallow: /*?sort=
"""
check("dollar anchor matches file end", allowed(WILD, "Googlebot", "/docs/a.pdf"), False)
check("dollar anchor not mid-path", allowed(WILD, "Googlebot", "/docs/a.pdf.html"), True)
check("wildcard in query", allowed(WILD, "Googlebot", "/list?sort=price"), False)

# Empty disallow means nothing is blocked; rules before any user-agent line belong to no group.
check("empty disallow allows", allowed("User-agent: *\nDisallow:\n", "Googlebot", "/x"), True)
check("orphan rule ignored", allowed("Disallow: /\nUser-agent: *\nAllow: /\n", "Googlebot", "/x"), True)

# A sitemap line inside a run of user-agent lines does not split the group.
SITEMAP_INSIDE = "User-agent: a\nSitemap: https://x/s.xml\nUser-agent: b\nDisallow: /\n"
check("sitemap does not split group", allowed(SITEMAP_INSIDE, "a", "/x"), False)
check("sitemap collected", rr.parse(SITEMAP_INSIDE)[1], ["https://x/s.xml"])

# Parent token fallback (googlebot-image uses the googlebot group when it has none).
PARENT = "User-agent: Googlebot\nDisallow: /nope\n\nUser-agent: *\nDisallow: /\n"
check("child token falls back to parent group", allowed(PARENT, "Googlebot-Image", "/ok"), True)
check("child token uses parent rules", allowed(PARENT, "Googlebot-Image", "/nope"), False)

# robots.txt itself is always fetchable.
check("robots.txt always allowed", allowed("User-agent: *\nDisallow: /\n", "Googlebot", "/robots.txt"), True)

# HTTP status of robots.txt decides before any rule.
check("404 means no restrictions", rr.evaluate(404, "", "Googlebot", "/x")["allowed"], True)
check("429 means disallow all", rr.evaluate(429, "", "Googlebot", "/x")["allowed"], False)
check("503 means disallow all", rr.evaluate(503, "", "Googlebot", "/x")["allowed"], False)
check("unreachable means disallow all", rr.evaluate(None, "", "Googlebot", "/x")["allowed"], False)

# Cloudflare's managed block is detected even though the owner never wrote it.
CF = "# BEGIN Cloudflare Managed content\nUser-agent: GPTBot\nDisallow: /\n# END Cloudflare Managed Content\n"
check("cloudflare managed block detected", rr.cloudflare_managed(CF), True)
check("plain file not flagged", rr.cloudflare_managed(NAMED), False)

if FAILURES:
    print("FAIL")
    for f in FAILURES:
        print(" -", f)
    sys.exit(1)
print("ok: robots_rules")
