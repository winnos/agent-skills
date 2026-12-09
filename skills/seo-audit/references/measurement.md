# Measurement — did it work, and why did traffic move

Load this when judging an outcome or diagnosing a drop. "Is the fix live" is the re-check in
`SKILL.md`; this is the later question of whether it helped.

## Before any change

Record the baseline, the change date, the affected URLs, the immediate technical acceptance check
(the finding's **Passes when**), the reporting window and the business outcome. Change one variable per
hypothesis — a title test changes only the title and description.

## How long to wait

| Change | Earliest honest read |
|---|---|
| canonical or duplicate consolidation | about 2 weeks |
| title or description (CTR) | 3–4 weeks, against a recorded baseline |
| merges and redirects | 30–60 days |
| field Core Web Vitals | after the 28-day CrUX window has rolled past the deploy |
| core update recovery | at least a week after the rollout completes, like-for-like periods |

Do not claim recovery from one fast local test, one day of data, or one ranking check.

## Reading Search Console honestly

- Data ends about two days before today.
- Never sum query rows to get total clicks; anonymised queries are missing from them.
- Average position is an aggregate, not a cause. Split by query, page, device, country and search type.
- Generative AI features are counted inside the normal Web totals. The Generative AI performance report
  (clicks and CTR added December 2026), Insights query groups and impression share are where AI
  Overview and AI Mode appearances show.
- A page missing from a top-N export is "not in the top N", not zero.
- Search Console clicks and analytics organic sessions should move together. If they diverge, suspect
  tracking, consent or a tag deploy before suspecting Google.

## A traffic drop, in order

1. **Is it real?** Rule out a reporting or tracking change; compare year over year for seasonal
   businesses; check for deploys in the window.
2. **Where?** Segment by page group, query type (brand, non-brand), device, country.
3. **Which pattern?**
   - position stable, CTR down → a SERP feature or AI Overview took the click;
   - position down, a new strong domain in the results → competition;
   - brand queries down → demand or reputation, not SEO;
   - sitewide drop right after a deploy → robots.txt, noindex, routing, canonical.
4. **Technical diff** of what changed in that window.
5. **External:** the Search Status Dashboard for updates. A date overlap with an update is a
   hypothesis, never proof.

Finish with one sentence: the cause, the evidence, and the data that would prove it wrong. If two
causes remain, name the data that separates them.

## Choosing a design, and saying which one you used

Holdout (strongest) → matched comparison → interrupted time series → before/after (weakest). Report
each result as an observation, an association or a cause, and never claim more than the design allows.

## Drift between deploys

A baseline snapshot per key URL — status, title, description, canonical, robots, H1, JSON-LD types, hash
of the main text — compared after each deploy catches regressions before traffic does. Treat a changed
canonical, an added noindex, a removed H1 or title, or a 2xx turning into an error as critical. When a
field is missing from either snapshot, report "not comparable", never "unchanged".
