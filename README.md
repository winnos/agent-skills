# agent-skills

[![tests](https://github.com/winnos/agent-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/winnos/agent-skills/actions/workflows/tests.yml)

SEO and GEO without folklore, plus engineering skills that verify before they claim. The ten skills work with Claude Code, Codex, Grok, and Devin.

The search reference sheets list their sources with the date they were checked; rows that haven't been re-checked say so. [SEO sources](skills/seo-audit/references/sources.md) · [AI crawler sources](skills/ai-search-visibility/references/ai-crawlers.md)

## Skills

| Skill | What it does |
| --- | --- |
| [seo-audit](skills/seo-audit/) | Check fetchability, crawl rules, indexing, canonical URLs, and content. Give each finding a live check. |
| [ai-search-visibility](skills/ai-search-visibility/) | Check AI crawler access and help sites become easier to cite and describe accurately. |
| [ground-claims](skills/ground-claims/) | Verify the facts behind an answer and distinguish observations from assumptions. |
| [debug](skills/debug/) | Reproduce a failure, trace its cause, and show the evidence before changing behavior. |
| [diff-review](skills/diff-review/) | Check whether a change does what it was intended to do and inspect the other paths through the code. |
| [edge-cases](skills/edge-cases/) | Rank production cases such as empty input, retries, and concurrent requests by what each could break. |
| [commit](skills/commit/) | Group changes by intent, stage explicit paths, and check for secrets before committing. |
| [secret-scan](skills/secret-scan/) | Find leaked credentials in the working tree, history, configuration, and logs, and identify what to rotate. |
| [improve-prompt](skills/improve-prompt/) | Make a prompt specific about its goal, context, output, and verification. |
| [order-work](skills/order-work/) | Put prerequisites in order, detect dependency cycles, and explain scheduling tradeoffs. |

## Install

Clone the repository once.

```sh
git clone https://github.com/winnos/agent-skills
```

From the same directory, run the command for your agent.

```sh
./agent-skills/install.sh --agent claude
./agent-skills/install.sh --agent codex
./agent-skills/install.sh --agent grok
./agent-skills/install.sh --agent devin
```

Repeat `--agent` to select several agents in one run, or install for all four.

```sh
./agent-skills/install.sh --agent all
```

The installer links skills to the clone by default. Keep the clone in place and run `git pull` in it to update linked skills. Use `--copy` for independent copies. Put skill names after the flags to install only those skills.

| Agent | Install directory |
| --- | --- |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.agents/skills/` |
| Grok | `~/.grok/skills/` |
| Devin | `~/.config/devin/skills/` |

Devin also reads `~/.agents/skills/` and `~/.claude/skills/` globally. If you install for Codex first, a later Devin install reuses the matching Codex entry. If you install for Devin first and Codex later, both entries stay on disk until you remove the Devin entry yourself. The installer reuses a matching shared entry for Devin even with `--copy`. Devin lists Claude Code skills as `/claude:<name>` and can list the Claude Code and Codex entries for the same skill separately.

The installer leaves existing entries untouched. To uninstall a skill, switch between link and copy, or refresh an installed copy, remove its entry yourself first.

The SEO and GEO ideas were distilled from public SEO/GEO skill repositories.
