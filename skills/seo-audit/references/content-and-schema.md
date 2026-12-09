# Content, intent and structured data

Load this for layers 7 and 8 of the audit.

## Intent comes before polish

- **Read the results first.** Classify the top ten for the target query by page type — product,
  category, comparison, listicle, how-to, definition, tool, forum, video. Six or more of one type is a
  strong signal; a near-even split means mixed intent. A page of the wrong type does not rank however
  well it is written: change the format before the copy.
- **Same page or separate pages?** Two queries that share three or more of their top-ten URLs belong on
  one page. Cluster by shared results, never by shared words.
- **Information gain.** Before writing anything new, state in one sentence what it adds that none of the
  ranking pages has. If you cannot, do not write it.

## What actually matters on the page

- A unique, accurate title that matches the H1 and the intent. Length is a truncation heuristic
  (roughly 50–60 characters), not a rule — say "may be truncated", never "too long for Google". Google
  rewriting a title is a signal the title is generic, stuffed or out of line with the page.
- A page-specific meta description. It affects the snippet and clicks, not ranking.
- The answer early, sections that stand on their own, real tables for comparisons, a visible author
  where it matters, sources for claims.
- **Internal links** are often the largest lever nobody pulls: descriptive anchors from strong related
  pages, a new page launched with at least a few contextual links, no orphans, links to final URLs.
- **Keep slugs stable.** Change the title to chase a year, never the URL.
- **Dates:** change the visible date and `dateModified` only with a substantive edit; keep
  `datePublished`.

## Quality and policy

- E-E-A-T is a concept from the rater guidelines, not a score. Trust matters most. Bylines alone do not
  fix quality; never invent authors, credentials, reviews or tests — on health, money or safety topics
  least of all.
- AI-assisted content is not spam by itself. **Scaled content abuse** — many low-value pages made to
  rank, by people, automation or both — is. So are doorway pages: if swapping the city or product name
  leaves the page reading fine, it is a doorway. Unreviewed machine translation at scale counts too.
- **Site reputation abuse:** third-party pages riding a host's ranking. Enforcement inside the EEA was
  adjusted in August 2026; do not reduce it to "no third-party content", and never move pages to evade
  an action.
- Spam policies apply to Google's generative AI responses as well (May 2026), and back-button hijacking
  is a listed malicious practice (April 2026).
- Helpful content is part of core ranking since March 2024, so a site with a lot of unhelpful content
  can drag on its good pages.

## Fastest wins, once the foundations pass

Queries where a page already sits around positions 8–20 with real impressions. Write down why each of
the top three wins; if you cannot name a reason, the gap is authority, not on-page. Make the smallest
change, record a baseline, wait three to four weeks, and stop after two rounds that move nothing.

**Cannibalisation:** two of your URLs rotating for the same query over about 90 days. Merge into the
stronger URL and 301 the other, unless the intents genuinely differ. Overlapping queries alone are not
cannibalisation.

## Do not report these as problems

Keyword density · word-count minimums (Google names none) · "exactly one H1" · meta keywords · missing
`rel=next/prev` · sitemap `priority` · a perfect Lighthouse score as a ranking goal · "duplicate content
penalty" (duplication is a consolidation problem) · DA/DR as Google metrics · link velocity · disavow as
routine hygiene (Google ignores most spam links; disavow is for a manual action or a known attack) ·
`geo.region` meta · `crawl-delay` for Google · requesting indexing again and again · a missing training
crawler as an SEO defect.

## Structured data

**Procedure:** identify the entity the page really shows → check Google's current feature docs, not
schema.org validity → reuse the site's existing mechanism → serialise safely → fill only facts the page
visibly shows → validate.

**Still earns Google features** (check the search gallery for the current list): Product with offers
(merchant listings and snippets — shipping and return policies included), Article/BlogPosting,
BreadcrumbList, Organization (logo, `sameAs`), VideoObject, Event, JobPosting, Recipe, review snippets
(not self-serving, no undisclosed incentives), DiscussionForumPosting, QAPage for genuine user Q&A,
LocalBusiness with a real address.

**Earns nothing in Search any more** — valid markup, not a defect, never promise it:

| Type | Status |
|---|---|
| FAQPage | rich results stopped showing 2026-05-07; documentation removed June 2026 |
| HowTo | rich results removed 2023 |
| Sitelinks search box (`WebSite` `SearchAction`) | retired 2024 |
| CourseInfo, ClaimReview, EstimatedSalary, LearningVideo, SpecialAnnouncement, VehicleListing | phased out 2025 |
| Practice problem | removed January 2026 |
| Dataset | used by Dataset Search only, not Search features |

**Facts worth knowing:** Article has no required properties. JSON-LD, Microdata and RDFa are all
supported — look for all three before saying a page has none. A CMS often injects JSON-LD client-side,
so "no JSON-LD in curl" is not "no structured data"; check the rendered page. Repeat critical facts
(price, availability) as visible text — many agents and converters drop `<script>` blocks. When
embedding JSON-LD in HTML, escape every `<` as the JSON escape `\u003c` so a value containing `</script>` cannot break out.
Structured data is not a ranking factor by itself, and Google says none is needed for its AI features.

**Honesty gate for generated markup:** never put an unverified price, rating, review count, credential
or date into live JSON-LD. Leave it out and list it under **To confirm** for the owner.

**Validate** with the Rich Results Test (renders JavaScript), the Schema.org validator for non-Google
types, and the Search Console enhancement reports.
