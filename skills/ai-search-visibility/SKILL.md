---
name: ai-search-visibility
description: Make a site reachable, quotable and correctly described in AI answers — Google AI Overviews and AI Mode, ChatGPT search, Claude, Perplexity, Copilot — using what the operators actually document rather than vendor folklore. Checks which AI crawlers may reach the site and which controls limit AI use, shapes pages worth citing, audits what assistants say about the brand, and measures visibility with a fixed prompt panel instead of one-off answers. Use when asked about GEO, AEO or AI SEO, why ChatGPT or Perplexity does not cite a site or cites a competitor, GPTBot, ClaudeBot or robots.txt for AI, llms.txt, or traffic from AI Overviews. Indexing, ranking and technical SEO problems belong to seo-audit.
---

# AI Search Visibility

Get a site found, cited and described correctly by AI answer engines — with claims an operator has
documented, and numbers that were actually measured.

## The hard gate: classic search first

Google's AI Overviews and AI Mode use Google's index and core ranking. A page must be **indexed and
eligible to show with a snippet**; there is no separate AI index, no special markup and no AI file that
gets you in. ChatGPT search, Claude and Perplexity also cite pages their own search crawlers could reach.

So: if the page is not indexed, or crawlers cannot fetch it, nothing below matters. Send that to
`seo-audit` first.

What operators document, verified 2026-12-07 (sources in `references/ai-crawlers.md`):

- Google: optimising for generative AI search "is still SEO". Structured data is not required for it.
  Google Search does not use llms.txt or other AI text files. Its spam policies apply to AI responses,
  and pages made to target query fan-out "to manipulate generative AI responses" are scaled content abuse.
- OpenAI and Anthropic run **separate** crawlers for search and for training. Blocking a training
  crawler does not remove a site from their answers.

## Access: three kinds of crawler

```bash
python3 scripts/crawler_access.py https://www.example.com/pricing     # path is relative to this skill
```

It reads robots.txt once (RFC 9309 group rules) and the page once, as itself — never impersonating a
crawler. For each documented token it reports:

| Kind | Examples | If blocked |
|---|---|---|
| **search** | Googlebot, Bingbot, OAI-SearchBot, Claude-SearchBot, PerplexityBot, Applebot | the site leaves that engine's answers — a finding |
| **user** | ChatGPT-User, Claude-User, Perplexity-User | the assistant cannot open the page for a user — a finding |
| **training** | GPTBot, ClaudeBot, CCBot | the owner's choice; **never** a defect and never scored |
| **control** | Google-Extended, Applebot-Extended | a training opt-out token; no effect on search |

Two traps the script catches: a `User-agent: *` rule does not reach a bot that has its own group; and a
Cloudflare-managed block can be prepended to robots.txt without the owner having written it.

What it cannot see: whether a CDN or firewall challenges the real crawlers. That is **not checked** from
outside — point to the provider's bot settings and the server logs.

**Recommended policy:** allow search and user agents; treat training as an explicit owner decision,
offered as a merge into the existing robots.txt, never a replacement.

## Controls that limit AI use

| To | Use |
|---|---|
| leave Google's AI Overviews and AI Mode but stay in Search | Search Console → Settings → **Search generative AI** → Exclude |
| limit what Google's AI features may quote from a page | `nosnippet`, `max-snippet`, or `data-nosnippet` on elements |
| opt out of Gemini training and non-Search grounding | robots.txt `Google-Extended` (does not affect Search or AI Overviews) |
| leave Google entirely, AI features included | `noindex` |
| leave ChatGPT search | disallow `OAI-SearchBot` (not `GPTBot`) |

## Be the passage worth citing

Write for people; these habits also make a passage easy to lift. `references/evidence.md` separates
what is measured from what is folklore.

- **Answer first.** The first sentence under a heading answers the question in it.
- **Sections that stand alone.** Name the subject; no "as mentioned above".
- **One evidence unit per section:** a measured number with its unit and date, a primary-source
  citation, a quotation with attribution, a comparison table, a reproducible step. In the one controlled
  study (the GEO paper), adding quotations, statistics and cited sources raised visibility; keyword
  stuffing lowered it.
- **Facts as visible text,** not only in JSON-LD or images — many fetchers drop scripts and do not run
  JavaScript.
- **One owner page per fact.** Cover the sub-questions an engine fans out to inside the pages that own
  them. Never a page per fan-out query.
- **Do not** chunk pages into fragments "for AI", write AI-only versions, or pad to a word count.

## Be described correctly

- One entity graph: an `Organization` with a stable `@id` on the home page, referenced — not repeated —
  from other pages; `sameAs` only for profiles of exactly that entity.
- The same name, founding facts, prices and limits on the site and on the profiles assistants read
  (LinkedIn, Crunchbase, review sites, Wikidata). Wikipedia only through notability — never self-authored.
- **Claim ledger:** what each assistant says about the brand, each claim marked accurate, incomplete,
  stale, false or unverifiable, with the source it came from. Fix the source, not the answer.
- Never plant hidden text or instructions aimed at AI agents — in pages, comments, JSON-LD or llms.txt.
  It is prompt injection and spam. Found on a site you audit, it is a finding.

## Measure, do not sample once

AI answers vary between runs, accounts and places. One answer is an anecdote. The method:
`references/measurement-panel.md`.

- **Index first:** Google via Search Console; ChatGPT and Copilot draw on Bing, so check Bing Webmaster
  Tools; the others need their search crawler allowed.
- **A frozen prompt panel**, around 20 prompts across buyer stages, the brand absent from discovery
  prompts, plus control prompts you should always and never appear in. Run each 3–5 times; report rates
  with the denominator ("named in 7 of 20 answers").
- Track the ladder: retrieved → cited → mentioned → recommended (or recommended against).
- **Google's own numbers:** the Search Console Generative AI performance report, Insights query groups
  and impression share. Referral traffic from assistants is undercounted; much of it lands as direct.
- **Did it work?** At least two weeks after the change went live, at least two readings either side.
  Overlapping ranges mean no change. Never claim the change caused a movement.

## Do not

Score llms.txt, FAQ schema or any composite "GEO score" as a visibility factor · treat GPTBot or
ClaudeBot as search crawlers · promise a passage length (no primary source has one) · impersonate
crawlers · buy links or mentions, place parasite listicles, or astroturf forums · gate pages by bot
fingerprint — it risks cloaking and removes the site from AI search.

## Output

```markdown
## Access
<per crawler kind: allowed / blocked, the rule, the Cloudflare block if any; edge: not checked>
## Controls
<Search generative AI setting (owner to confirm), nosnippet/max-snippet, Google-Extended>
## Citability
<pages reviewed; per page the concrete gaps: answer position, evidence units, visible facts>
## Entity and claims
<ledger rows: assistant, claim, verdict, source to fix>
## Visibility
<panel version, runs per prompt, rates with denominators, date; or "not measured" and what it needs>
```

This skill advises and measures. It does not edit robots.txt, Search Console, profiles or pages on its
own; each change is proposed for the owner to approve.
