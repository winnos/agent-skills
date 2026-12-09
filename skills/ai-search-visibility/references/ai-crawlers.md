# AI crawlers and controls — what each operator documents

Load this when deciding a robots.txt policy or explaining a crawler result. **Verified 2026-12-07**
unless marked otherwise; operators rename and add tokens, so re-check the source before relying on a row.

| Token | Operator | Kind | What it does | Source |
|---|---|---|---|---|
| Googlebot | Google | search | Google Search, including AI Overviews and AI Mode — there is no separate AI crawler | Google AI optimization guide |
| Google-Extended | Google | control | robots.txt token, not a crawler: limits training and grounding of Gemini and other products outside Search. Not a ranking signal; no effect on inclusion in Search or AI Overviews | https://developers.google.com/crawling/docs/google-extended |
| Bingbot | Microsoft | search | Bing index; Copilot answers draw on it | Bing Webmaster documentation |
| OAI-SearchBot | OpenAI | search | ChatGPT search. Sites that disallow it are not shown in ChatGPT search answers; changes take about 24 hours | https://platform.openai.com/docs/bots |
| ChatGPT-User | OpenAI | user | fetches for a user's request; robots.txt rules may not apply; not used to decide search inclusion | same |
| GPTBot | OpenAI | training | content that may be used to train models | same |
| OAI-AdsBot | OpenAI | other | visits only pages submitted as ads | same |
| Claude-SearchBot | Anthropic | search | indexing for Claude's search; blocking it may reduce visibility | Anthropic help center article on its crawlers (support.anthropic.com, article 8896518) |
| Claude-User | Anthropic | user | fetches for a Claude user; blocking it may reduce visibility | same |
| ClaudeBot | Anthropic | training | training data collection | same |
| PerplexityBot | Perplexity | search | Perplexity's search index | Perplexity crawler docs (not re-checked here) |
| Perplexity-User | Perplexity | user | fetches for a user; generally ignores robots.txt | same (not re-checked here) |
| Applebot / Applebot-Extended | Apple | search / control | Siri and Spotlight; `-Extended` opts out of Apple model training only | Apple support article 119829 (not re-checked here) |
| CCBot | Common Crawl | training | public crawl dataset that model builders use | Common Crawl FAQ |

`anthropic-ai` and `Claude-Web` are legacy tokens absent from Anthropic's current documentation.

## Google's controls for generative AI

From "Control how your content is used for generative AI at Google" —
https://developers.google.com/search/docs/fundamentals/gen-ai-controls

| Control | Where | Effect |
|---|---|---|
| **Search generative AI** | Search Console → Settings | Include (default), Exclude, or Inherit. Exclude removes the site's links and content from AI Overviews, AI Mode and Discover generative features within 1–2 days (longer for cached content). Not a ranking or inclusion signal for the rest of Search. Available to all sites since 2026-08-31 |
| `Google-Extended` | robots.txt | training and non-Search grounding only |
| `nosnippet`, `max-snippet`, `data-nosnippet` | meta robots or `X-Robots-Tag` | `nosnippet` and `max-snippet` also keep content from being used as direct input to AI Overviews and AI Mode |
| `noindex` | meta robots or `X-Robots-Tag` | out of Google Search, AI features included |

Google's own summary: to leave Search AI features but still allow training, use the Search Console
control and do not disallow Google-Extended; to opt out of everything, use both.

## Robots.txt mechanics that audits get wrong

- A crawler obeys only the group that names it. `User-agent: *` rules do not reach a bot with its own
  group, so a training opt-out group must repeat any rule meant for everyone.
- Consecutive `User-agent` lines form one group.
- `Disallow: /` under `*` with only `Googlebot` allowed removes Bing, Copilot and every AI search crawler.
- Cloudflare can prepend a managed block (`# BEGIN Cloudflare Managed content`) that disallows AI
  crawlers; the owner sees it in the served file, not in their own.
- robots.txt answering 5xx or 429 makes compliant crawlers stop entirely; a 404 means no restrictions.

## Edge and firewall

Robots.txt is a request; a CDN or firewall decides what actually gets through. A request with a crawler's
user agent from your own IP is not that crawler — verified-bot rules check IPs — so do not test this
way. Read the provider's bot settings (Cloudflare AI Crawl Control when responses carry `cf-ray`;
Vercel's firewall when they carry `x-vercel-id`) and the server logs, filtering real crawlers by the
operator's published IP ranges or reverse DNS.

## llms.txt

A proposal (llmstxt.org) for a curated Markdown index at `/llms.txt`. Google states Google Search does not
use it and that it neither helps nor hurts. No search operator in this table documents reading it.
Its realistic use is documentation read by coding agents. If a site has one, check that its links resolve
to canonical 200 pages; never score it, never promise it.
