"""robots.txt evaluation per RFC 9309, as Google documents it.

Standard library only. Imported by the probe scripts that sit beside it; also runnable on its own:

    python3 robots_rules.py <robots.txt file> <user-agent token> <path>

The rules that broken audits get wrong, and this module gets right:
- A crawler obeys only the group that names it. Rules under `User-agent: *` do NOT reach a crawler
  that has a group of its own, so a `*` rule is not evidence about GPTBot when a GPTBot group exists.
- Consecutive `User-agent` lines share one group; several groups naming the same agent are merged.
- Agent matching is case-insensitive.
- Among matching rules the longest path pattern wins; on a tie, `Allow` wins. `*` and `$` are
  supported. No matching rule means allowed. `/robots.txt` itself is always allowed.
- The HTTP status of robots.txt decides before any rule is read: 2xx = parse; 4xx other than 429 =
  no restrictions; 429, 5xx or unreachable = treat the whole site as disallowed.
"""

import re
import sys

CLOUDFLARE_MANAGED_MARKER = "BEGIN Cloudflare Managed content"


def parse(text):
    """Return (groups, sitemaps). Each group is {"agents": [lowercase tokens], "rules": [(allow, path)]}."""
    groups, sitemaps = [], []
    current = None
    last_was_agent = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        field, value = line.split(":", 1)
        field, value = field.strip().lower(), value.strip()
        if field == "user-agent":
            if current is None or not last_was_agent:
                current = {"agents": [], "rules": []}
                groups.append(current)
            current["agents"].append(value.lower())
            last_was_agent = True
        elif field in ("allow", "disallow"):
            last_was_agent = False
            if current is None:
                continue  # a rule before any user-agent line belongs to no group
            current["rules"].append((field == "allow", value))
        elif field == "sitemap":
            sitemaps.append(value)
            # a sitemap line does not end the user-agent run; it belongs to no group
        else:
            last_was_agent = False
    return groups, sitemaps


def select_rules(groups, agent):
    """Rules that apply to `agent` (a product token such as 'Googlebot' or 'OAI-SearchBot').

    Returns (rules, matched_by) where matched_by is the agent string of the group used:
    the exact token, a shorter parent token (googlebot for googlebot-image), '*', or None.
    """
    token = agent.lower()
    exact = [g for g in groups if token in g["agents"]]
    if exact:
        return [r for g in exact for r in g["rules"]], token
    parents = sorted(
        {a for g in groups for a in g["agents"] if a != "*" and token.startswith(a + "-")},
        key=len, reverse=True)
    if parents:
        parent = parents[0]
        return [r for g in groups if parent in g["agents"] for r in g["rules"]], parent
    star = [g for g in groups if "*" in g["agents"]]
    if star:
        return [r for g in star for r in g["rules"]], "*"
    return [], None


def _pattern_regex(pattern):
    anchored = pattern.endswith("$")
    body = pattern[:-1] if anchored else pattern
    regex = "".join(".*" if ch == "*" else re.escape(ch) for ch in body)
    return re.compile(regex + ("$" if anchored else ""))


def decide(rules, path):
    """Return (allowed, winning_rule) for a URL path (with query string, if any)."""
    if path == "/robots.txt":
        return True, None
    best = None  # (length, allow, pattern)
    for allow, pattern in rules:
        if not pattern:
            continue  # an empty Disallow allows everything; an empty Allow says nothing
        if _pattern_regex(pattern).match(path):
            length = len(pattern)
            if best is None or length > best[0] or (length == best[0] and allow and not best[1]):
                best = (length, allow, pattern)
    if best is None:
        return True, None
    return best[1], ("Allow: " if best[1] else "Disallow: ") + best[2]


def status_policy(status):
    """What a robots.txt HTTP status means before any rule is read.

    Returns 'parse', 'allow_all' or 'disallow_all'. `status` None means unreachable.
    """
    if status is None or status == 429 or status >= 500:
        return "disallow_all"
    if 400 <= status < 500:
        return "allow_all"
    if 200 <= status < 300:
        return "parse"
    return "disallow_all"  # an unresolved redirect loop or 1xx: be conservative and say so


def evaluate(status, text, agent, path):
    """One decision record for (agent, path), ready to print or serialise."""
    policy = status_policy(status)
    record = {"agent": agent, "path": path, "robots_status": status, "policy": policy}
    if policy != "parse":
        record.update(allowed=(policy == "allow_all"), group=None, rule=None)
        return record
    groups, _ = parse(text)
    rules, matched = select_rules(groups, agent)
    allowed, rule = decide(rules, path)
    record.update(allowed=allowed, group=matched, rule=rule)
    return record


def cloudflare_managed(text):
    return CLOUDFLARE_MANAGED_MARKER.lower() in text.lower()


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: robots_rules.py <robots.txt file> <user-agent token> <path>")
    with open(sys.argv[1], encoding="utf-8", errors="replace") as fh:
        body = fh.read()
    print(evaluate(200, body, sys.argv[2], sys.argv[3]))
