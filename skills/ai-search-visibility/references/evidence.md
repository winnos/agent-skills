# Evidence — what is measured, what is folklore

Load this before quoting a number about AI search, or when someone cites a study at you.

## The one controlled study: the GEO paper

Aggarwal et al., "GEO: Generative Engine Optimization", KDD 2024, arXiv 2311.09735 (v3 checked).

- **Setup:** gpt-3.5-turbo wrote answers from a fixed set of the top five Google results for each query;
  the metric was how much of the answer each source received (position-adjusted word count).
- **Results:** adding quotations ≈ +41%, statistics ≈ +31%, citing sources and fluency ≈ +28% each;
  keyword stuffing ≈ −8%. The abstract says "up to 40%".
- **The caveat almost everyone drops:** citing sources gave **+115% to the source ranked fifth and −30%
  to the source ranked first**; quotations and statistics showed the same pattern. The methods help
  lower-ranked sources and can cost a source that already leads.
- **What it does not say:** anything about getting retrieved in the first place (sources were fixed),
  and nothing about passage length.

Quote it as: in a simulated engine over already-retrieved sources, quotations, statistics and citations
raised a source's share of the answer, mostly for lower-ranked sources.

## Common claims, and their status

| Claim | Status |
|---|---|
| "134–167 words is the optimal citation length" | no primary source; repos attribute it to the GEO paper, which has no length finding; others say 40–60, 40–80, 120–180 |
| "Brand mentions matter 3× more than backlinks" / "YouTube correlation 0.737" | one vendor's correlation across brands; not causal; Google warns against chasing inauthentic mentions |
| "+115% visibility" for a technique | the rank-five figure above, quoted without the rank-one loss |
| "AI engines read llms.txt" | undocumented by every operator; Google says Search does not use it |
| "FAQ schema gets you into AI answers" | Google: no special markup needed; FAQ rich results ended 2026-05-07 |
| "GPTBot / ClaudeBot power ChatGPT / Claude search" | wrong: training crawlers; search uses OAI-SearchBot and Claude-SearchBot |
| "Google-Extended controls AI Overviews" | wrong: the Search generative AI setting and snippet controls do |
| "AI crawlers never run JavaScript" | too absolute: Google's AI features use Googlebot, which renders; say "assume non-Google AI fetchers do not render" |
| per-engine "preferences" (Claude likes nuance, Gemini likes 40–60 words) | assertions with no method |
| citation-share and uplift percentages from tracking vendors | dated snapshots of one vendor's panel; useful as a hypothesis, never as a forecast |

## Rules for using any of it

- Evidence order: the operator's documentation → controlled experiments → observational vendor data →
  anecdotes. Documentation wins on eligibility and controls; everything else is a hypothesis to test on
  the site's own panel.
- Never turn a study's percentage into a forecast for a client.
- A composite "GEO score" built from weighted checklists has never been validated against observed
  citations. If you show one, call it unvalidated and leave out what was not measured.
