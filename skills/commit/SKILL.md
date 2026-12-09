---
name: commit
description: Turn a messy working tree into a series of coherent commits and push them — group changes by intent, stage each group by explicit path, check for secrets, and keep going until nothing in scope is left uncommitted. Use when asked to commit everything, clean up the commit stack, group changes, split a big change, or push finished work.
---

# Commit Split

Turn the current working tree into commits a reader can follow, then push when there is somewhere
obvious to push to.

This is for committing work that already exists. It is not an editing session.

## Hard rule

**Never change product code or docs to make committing easier.** If validation exposes a real
problem, report it and leave the tree intact unless the user asks for a fix.

The temptation is specific and worth naming: a lint error blocks the commit, so the file gets
"tidied" as part of the commit. Now the diff contains an unrelated change nobody reviewed, attached
to a message that does not mention it.

## Flow

1. **See everything**, including what is easy to miss:
   ```bash
   git status --porcelain=v1        # staged, unstaged, untracked, renamed, deleted
   git diff --stat                  # unstaged
   git diff --cached --stat         # already staged
   ```
   Untracked files are the usual casualty — a new file the change depends on gets left behind, and
   the commit does not build on a fresh clone.

   Anything already staged before you started is someone's earlier decision. Note it and report it;
   do not let it ride into the first group's commit.

2. **Group by intent, not by file type.** The question for each file is *which single change was
   this part of?* — not *is this a test or a doc?*. A feature and its test and its doc are usually
   one commit; two unrelated fixes in one file are two commits and need staging by hunk.

3. **Stage each group explicitly, by path:**
   ```bash
   git add path/one path/two
   git add -p path/three            # when one file spans two groups
   ```
   **Never `git add -A` and then decide how to split.** Staging everything first and splitting
   afterwards means every commit has to be carved back out of a fully staged index, and it is how
   an unrelated file rides along unnoticed. Decide the group, then stage that group.

   Then `git diff --cached --name-only` must list exactly this group and nothing else — whatever
   else is in the index goes into this commit without anyone deciding it should.

4. **Check the staged group for secrets**, in the content and in the filenames:
   ```bash
   # KEYS is the same pattern secret-scan uses; keep the two in step
   KEYS='BEGIN [A-Z ]*PRIVATE KEY|gh[pousr]_[A-Za-z0-9_]{36,}|github_pat_[A-Za-z0-9_]{22,}|glpat-[A-Za-z0-9_-]{20,}|sk-[A-Za-z0-9_-]{20,}|[rs]k_live_[0-9A-Za-z]{24,}|xox[baprs]-[0-9A-Za-z-]{10,}|hooks\.slack\.com/services/T|AIza[0-9A-Za-z_-]{35}|AKIA[0-9A-Z]{16}|shp(at|ca|pa|ss)_[0-9a-fA-F]{32}|ntn_[0-9A-Za-z]{40,}|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}|(mongodb(\+srv)?|postgres|postgresql|mysql|redis|amqp)://[^[:space:]:@/]+:[^[:space:]@]+@'
   NAMED='(api[_-]?key|secret|token|password|passwd|credential|client_secret)[[:space:]]*[:=][[:space:]]*[A-Za-z0-9/_+-]{12,}'
   git grep --cached -nIiE "$KEYS|$NAMED" -- path/one path/two | cut -d: -f1,2
   git diff --cached --name-only | grep -iE '(^|/)\.env($|\.)|\.(key|pem|p12|pfx)$|credentials\.json|secrets\.json' | grep -v '\.env\.example$'
   ```
   Scan **after** staging, not before. `git diff HEAD` never shows an untracked file, and the index
   holds nothing until the group is added — so a new `.env` or a new file with a key in it, the most
   likely place for one, passes a scan run earlier.

   The second line matters as much as the first: a `.env` or a `.pem` committed whole often contains
   nothing that matches a keyword pattern.

   Database connection strings are the most-missed category — `postgres://user:pass@host` carries a
   live password and looks like a URL.

   A hit stops the commit. Report the file and line with the value masked — the `cut` above prints
   only `file:line`, because the matching line *is* the credential and echoing it puts it in a log.
   Do not commit anything from that group until it is resolved — a secret that lands in history is
   not removed by deleting it in a later commit. Unstage it (`git reset HEAD <file>`), add it to
   `.gitignore`, and move the value to the environment.

5. **Run the repo's own checks** when code changed, before committing that group. If checks are
   unavailable, slow, or already failing for unrelated reasons, say so in the final report rather
   than silently skipping.

6. **Commit:**
   ```bash
   git commit -m "type(scope): subject"
   ```
   Single-line conventional commit. No body unless it carries information the diff cannot — a
   reason, a trade-off, an issue reference. No mention of tooling or of how the change was produced.
   Never `--no-verify`: a hook that fails is a check that failed, and step 5 applies to it.

   | Type | For |
   |---|---|
   | `feat` | new behavior |
   | `fix` | a defect repaired |
   | `perf` | faster, same behavior |
   | `refactor` | restructured, same behavior |
   | `test` | tests only |
   | `docs` | documentation only |
   | `style` | formatting only, no logic |
   | `build` · `ci` | build system, pipeline |
   | `chore` | dependencies, config, maintenance |

   Subject under 72 characters, imperative present tense ("add", not "added" or "adds"), no full
   stop at the end. Say **what** changed, not how — the diff already shows how.

7. **Re-check and continue:**
   ```bash
   git status --porcelain=v1
   ```
   Repeat from step 2 until nothing in scope remains. This loop is what stops the common failure:
   two clean commits made, a third group forgotten, and the tree left dirty with nobody noticing.

8. **Push**, when there is a clear destination:
   ```bash
   git push
   git push -u origin <branch>      # only when remote and branch name are clearly correct
   ```
   No upstream and no obvious remote means stop and ask. Never force-push.

## Grouping

| Good | Bad |
|---|---|
| `refactor(auth): extract token validation helper` | `chore: update files` |
| `feat(users): add email verification endpoint` | `docs: update docs and app code` |
| `test(users): cover email verification flow` | `fix: various fixes` |

A commit message you cannot write specifically is a sign the group is wrong, not a sign you need a
vaguer message. Split it again.

Keep dependency order: a commit should build on the one before it. A test commit that precedes the
code it tests leaves a broken commit in history, which makes bisect useless later.

## Edge cases

| Situation | Do |
|---|---|
| Tree already clean | say so, name the most recent relevant commit, do not invent a commit |
| One file, two unrelated changes | `git add -p`, and say in the report that the file was split by hunk |
| Generated files in the diff | separate commit, or exclude them — never mixed into a feature commit |
| Deletions and renames | `git status` shows them; stage explicitly, they are easy to leave behind |
| Something out of scope appears | leave it uncommitted and report it; do not decide for the user |

## Final report

State: the commits created, the push result, which checks ran, and **what was left uncommitted and
why**. That last part is the one people omit, and it is the one that matters — a tree you believed
was clean and is not is worse than one you knew was dirty.
