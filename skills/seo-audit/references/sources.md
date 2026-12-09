# Sources

Primary sources behind the claims in this skill. **Verified 2026-12-07** against the live pages; re-check
anything dated before relying on it, and prefer the changelog for "is this still live".

| Claim | Source |
|---|---|
| What changed, and when | Google Search documentation updates — https://developers.google.com/search/updates |
| FAQ rich results stopped 2026-05-07; docs removed 2026-06-15 | same changelog, entries of 2026-05-08 and 2026-06-15 |
| Spam policies apply to generative AI responses (2026-05-15) | same changelog |
| Back-button hijacking under malicious practices (2026-04-13) | same changelog; Google spam policies |
| Site reputation abuse enforcement adjusted in the EEA (2026-08-28) | same changelog; Google spam policies |
| noindex in JavaScript pages is not well defined (2025-12-15); canonical must match raw HTML or be omitted (2025-12-17); non-200 pages may not be rendered (2025-12-18) | same changelog; JavaScript SEO basics |
| Crawler docs, robots.txt spec, crawl budget, HTTP status codes moved to Google's crawling site (Nov–Dec 2025) | same changelog; https://developers.google.com/crawling |
| AI features: indexed and snippet-eligible; no special markup; Google Search does not use llms.txt; fan-out page farms are scaled content abuse | AI optimization guide (the former "AI features and your website" page redirects there since 2026-12-02) — https://developers.google.com/search/docs/fundamentals/ai-optimization-guide |
| AI features reporting: Generative AI performance report, Insights query groups, impression share (2026-12-01) | same changelog; the guide above |
| Robots meta tags, `X-Robots-Tag`, `nosnippet`, `max-snippet`, `data-nosnippet` | https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag |
| Choosing between noindex, disallow, auth, canonical, removal | https://developers.google.com/search/docs/crawling-indexing/control-what-you-share |
| Core Web Vitals thresholds (LCP 2.5 s, INP 200 ms, CLS 0.1 at p75) | https://web.dev/articles/vitals |
| Next.js streaming status and metadata behaviour | Next.js documentation (`notFound`, `redirect`, `generateMetadata`, `htmlLimitedBots`) |

**Not used as evidence:** vendor correlation studies, uplift percentages, composite "SEO scores", and
leaked-document or trial-exhibit interpretations. Where one is useful as a hypothesis, say so and say
where it came from.
