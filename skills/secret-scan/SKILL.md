---
name: secret-scan
description: Find credentials that have leaked into a repository — in the working tree, in history, in config and in logs — and say what has to be rotated. Use before pushing, before making a repository public, after an accidental commit, when onboarding an unfamiliar repository, or on a schedule.
---

# Secret Scan

Find credentials where they should not be, and be clear about what removing them does and does not
fix.

## The rule that decides everything

**A secret that reached a shared remote is compromised. Deleting it does not undo that.**

It is in history, in every clone, in forks, in CI caches, and possibly in a proxy or a mirror. The
only remedy is rotation — issue a new credential and revoke the old one. Removing the line is
housekeeping done after the actual fix.

Say this plainly whenever you find one. The most expensive mistake here is a team that deletes the
line, feels safe, and leaves a live key in a public history.

## Scan four places

Three of them get skipped.

Two patterns, set once and used in every step below. `KEYS` matches credential **formats** — a
prefix and a shape a provider issues, so a hit is probably a real key. `NAMED` matches a value
assigned to a credential-sounding name, which is noisier and worth it only in the working tree.

```bash
KEYS='BEGIN [A-Z ]*PRIVATE KEY|gh[pousr]_[A-Za-z0-9_]{36,}|github_pat_[A-Za-z0-9_]{22,}|glpat-[A-Za-z0-9_-]{20,}|sk-[A-Za-z0-9_-]{20,}|[rs]k_live_[0-9A-Za-z]{24,}|xox[baprs]-[0-9A-Za-z-]{10,}|hooks\.slack\.com/services/T|AIza[0-9A-Za-z_-]{35}|AKIA[0-9A-Z]{16}|shp(at|ca|pa|ss)_[0-9a-fA-F]{32}|ntn_[0-9A-Za-z]{40,}|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}|(mongodb(\+srv)?|postgres|postgresql|mysql|redis|amqp)://[^[:space:]:@/]+:[^[:space:]@]+@'
NAMED='(api[_-]?key|secret|token|password|passwd|credential|client_secret)[[:space:]]*[:=][[:space:]]*[A-Za-z0-9/_+-]{12,}'
```

`KEYS` covers private keys; GitHub tokens of every kind (`ghp_` `gho_` `ghu_` `ghs_` `ghr_` and
fine-grained `github_pat_`); GitLab `glpat-`; OpenAI and Anthropic `sk-…`; Stripe live `sk_live_` /
`rk_live_`; Slack tokens and incoming webhooks; Google `AIza`; AWS `AKIA`; Shopify `shpat_` `shpca_`
`shppa_` `shpss_`; Notion `ntn_`; JWTs; and database URLs with a password in them. Add the format of
any other provider the repository talks to — a scan that does not know a key's shape walks past it.

**1. Working tree**
```bash
grep -rInE "$KEYS|$NAMED" . --exclude-dir=.git --exclude-dir=node_modules --exclude-dir=.venv
```

**2. History** — where the real problem usually is:
```bash
git log --all -p | grep -inE "$KEYS"
git log --all --diff-filter=A --name-only | grep -iE '\.env$|\.pem$|\.p12$|credentials|serviceaccount.*\.json'
```
History gets the full `KEYS` list, not a shorter one: a token type the history scan omits is
exactly the one that was committed and deleted, and nothing else will find it.
A `.env` deleted three months ago is still fully readable to anyone with a clone.

**3. Files that should never be tracked**
```bash
git ls-files | grep -iE '\.env|\.pem$|\.key$|\.p12$|id_rsa|credentials\.json|serviceaccount'
```

**4. Where secrets leak without being committed** — logged values, error responses that echo
config, secrets passed as command arguments (visible in the process list), values baked into
frontend bundles at build time.

## Judge each hit

Automated matching produces false positives, and treating them all as real gets the whole report
ignored:

| Probably real | Probably not |
|---|---|
| high-entropy string matching a known key format | `password: "changeme"`, `token: <YOUR_TOKEN>` |
| a private key block | a key in a test fixture that was never valid |
| a value that matches a live service's format | an example in documentation |
| `.env` with populated values | `.env.example` with empty ones |
| a JWT in config, a script or a fixture that calls a real service | a JWT built inline by a test that signs its own |
| a literal value beside the name | a name read from the environment (`process.env.X`, `os.getenv("X")`) |

When unsure, treat it as real and say why you are unsure. The cost of an unnecessary rotation is an
hour; the cost of a missed live key can be everything the credential reaches.

## Report — and be careful with the report itself

**Never paste the secret's value.** Give the path, the line, and enough of the format to identify
which credential it is. A report naming secrets is itself a secret, and it will be pasted into chat.

```markdown
## Found
| Where | What | Reached remote? | Action |
|---|---|---|---|
| `src/config.ts:12` | Slack bot token (`xoxb-…`) | yes, 2026-03 | **rotate now**, then remove |
| `test/fixtures/key.pem` | RSA private key | yes | confirm never valid; if it was, rotate |

## Rotate first, in this order
1. <credential> — <where to rotate it>

## Then clean up
- remove from the working tree, add to `.gitignore`
- history rewrite: only with the team's agreement — it breaks every existing clone

## Prevent
- <what would have caught this before the commit>
```

## Order matters

Rotate first. Clean up second. Rewriting history before rotating leaves the live credential exposed
for as long as the rewrite takes, and it destroys the record of what happened while everyone is
still working out the scope.
