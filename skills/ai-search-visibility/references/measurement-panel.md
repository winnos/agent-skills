# Measuring AI visibility

Load this when building or re-running a visibility measurement.

## 1. The panel

Write it once, version it, and change it only by issuing a new version; compare only prompts both
versions share.

| Stage | Example shape | Brand named? |
|---|---|---|
| discovery | "best tools for <job> for <audience>" | never |
| constraint | "<job> tool that works with <platform> under <budget>" | never |
| head-to-head | "<brand> vs <competitor> for <job>" | yes |
| switching | "alternatives to <competitor> for <job>" | no |
| entity | "what is <brand>", "who makes <product>" | yes |

About 20 prompts across these stages. Add **controls**: two prompts the brand must always appear in (its
own name plus its category) and two it can never appear in (an unrelated category). A control that
flips means the engine or the method changed, not the site.

## 2. Running it

- Each prompt **3–5 times**, in clean sessions without personal history, same locale, recorded date.
- Per answer record: whether the engine searched; the sources it returned; the sources it cited; whether
  the brand was mentioned; whether it was recommended (and in which position, or recommended against);
  any factual error, word for word.
- An API with web search is not the consumer product — results differ by model routing, location and
  account. Say which one was measured. A failed call is "error", never "not cited".
- Label a run that used only a web-search tool as a proxy for the engine, not as the engine.

## 3. Reporting

- Rates with denominators: "cited in 6 of 25 answers (5 prompts × 5 runs), ChatGPT search, 2026-12-07".
- The ladder per engine: retrieved → cited → mentioned → recommended, plus recommended against.
- The claim ledger: assistant, claim, verdict (accurate, incomplete, stale, false, unverifiable), the
  source the claim came from, the fix at that source.

## 4. Google's own reporting

- Search Console: the Generative AI performance report (impressions; clicks and CTR since December 2026),
  Insights query groups that led to AI Overview and AI Mode appearances, and impression share — how
  often generative answers linked the site.
- AI feature clicks are also counted inside the normal Web totals; they cannot be split out there.

## 5. Analytics

Referral traffic from assistants is real but undercounted: links copied out of an answer and apps that
strip the referrer arrive as direct. In GA4, a custom channel above Referral (channels are matched in
order) with an anchored source regex such as
`^(.*\.)?(chatgpt\.com|perplexity\.ai|claude\.ai|gemini\.google\.com|copilot\.microsoft\.com)$`, excluding
paid mediums. Ask "how did you hear about us?" with "what did you ask the AI?" as a follow-up — it catches
the influence no referrer shows.

## 6. Did a change work?

- At least **two weeks** after the change went live, at least **two panel readings before and two after**.
- If the before and after ranges overlap, report "within the usual range" — not a win, not a loss.
- List everything else that changed in the period. Report an association; never claim the change caused
  the movement.
