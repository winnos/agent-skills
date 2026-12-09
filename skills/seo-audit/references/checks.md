# Technical checks — how to verify each, and what it catches

Load this when working through the layers in `SKILL.md`. Commands assume a site you may audit.
`seo_probe.py` automates the ones marked **(probe)**.

## 1. Access

- **robots.txt status** **(probe)**. 2xx is parsed. 4xx other than 429 means *no restrictions* — a
  missing robots.txt is fine. 429, 5xx or no answer means compliant crawlers treat the whole site as
  disallowed. `curl -s -o /dev/null -w '%{http_code}\n' https://site/robots.txt`
- **robots.txt rules** **(probe)**. A crawler obeys only the most specific group that names it; rules
  under `User-agent: *` do not reach a crawler with its own group. Consecutive `User-agent` lines share
  one group. Longest matching path wins; a tie goes to `Allow`. Google ignores `crawl-delay` and a
  `noindex` line in robots.txt. Blocking CSS or JS breaks rendering.
- **The default-deny trap.** `User-agent: *` / `Disallow: /` plus `User-agent: Googlebot` / `Allow: /`
  silently removes Bing — and with it Copilot and DuckDuckGo — and every AI search crawler.
- **Edge blocking.** A CDN or firewall can challenge crawlers while robots.txt allows them. You cannot
  verify this from outside without impersonating a bot; report it **not checked** and point to the
  provider's bot settings and the server logs. Verify a claimed Googlebot by reverse DNS or Google's
  published IP ranges, never by the user-agent string.

## 2. Status and redirects

- **Soft 404** **(probe)**. Request a path that cannot exist:
  `curl -s -o /dev/null -w '%{http_code}\n' https://site/zz-does-not-exist-$(date +%s)` must be 404 or
  410. An audited page that returns 200 with the same title as that error page is a soft 404.
- **Chains and loops** **(probe)**. `curl -sIL -o /dev/null -w '%{url_effective} %{num_redirects}\n' URL`.
  One 301 or 308 hop to the final URL. 302 and 307 are weaker signals of a permanent move.
- **Host variants** **(probe)**. http/https × apex/www must all end on one URL in one hop. Two hosts
  both answering 200 is duplication. Some platforms force HTTPS first (two hops); flag, do not fail.
- **Removed pages.** Send each to its closest equivalent, or return 404/410. Redirecting everything
  removed to the home page is treated as a soft 404.
- **Non-200 pages may not be rendered** by Google at all (documented December 2025).

## 3. Indexability

- **noindex** **(probe)**: `<meta name="robots|googlebot">` and every `X-Robots-Tag` header, including
  ones scoped to a bot (`googlebot: noindex`). Check templates and CDN or proxy rules — an origin-wide
  `X-Robots-Tag: noindex` passing through a reverse proxy deindexes production.
- **noindex behind a disallow** **(probe)**: robots.txt blocks the URL, so the noindex is never read and
  the URL can stay indexed without content. Order: noindex first; disallow only after it drops out.
- **noindex and JavaScript.** Do not ship `noindex` in the raw HTML expecting script to remove it; Google
  calls that behaviour "not well defined" (December 2025).

**Use the control that matches the goal:**

| Goal | Control |
|---|---|
| keep private | authentication — not robots.txt, not noindex |
| keep out of the index | crawlable page with `noindex` |
| stop crawling | robots.txt `Disallow` (the URL can still be indexed from links) |
| consolidate duplicates | 301, or `rel=canonical` |
| retire | 404 or 410 |
| remove urgently | Search Console Removals, plus one of the lasting controls above |

## 4. Rendering

- Compare the raw HTML (`curl -sL URL`) with the rendered DOM (URL Inspection → View crawled page, or a
  headless browser) for title, H1, meta description, canonical, robots and main text.
- Links must be real `<a href>` elements, not click handlers or `javascript:` URLs. Content must not
  need clicks, scrolling, cookies or permissions to appear.
- The raw-HTML text count **(probe)** is what non-rendering fetchers — most AI fetchers among them — see.
- **Next.js:** if `notFound()` or `redirect()` runs after streaming has started inside a Suspense
  boundary, the response stays 200 and a `noindex` meta is injected; a real 404 or 301 needs the call
  before any Suspense boundary. Check with `curl -sI` on a missing slug. Metadata from
  `generateMetadata` may be streamed into `<body>` for JavaScript-capable bots; fetch with a plain
  client to see what HTML-only bots get.

## 5. Consolidation

- **Canonical** **(probe)**: one absolute URL, in `<head>`, self-referencing on pages that should rank,
  returning 200 without a redirect, not `noindex`. Never canonicalise page 2+ to page 1, or a
  translation to another language.
- **Raw versus rendered canonical.** Google asks for the same canonical in both, or none in the raw HTML
  (December 2025).
- **Declared versus chosen.** The tag is a declaration; only URL Inspection's Google-selected canonical
  shows what Google picked. A mismatch on a high-traffic page is P0 or P1. After a fix, Google may keep
  the old cluster for about two weeks.
- **Duplicate URL tests:** trailing slash, upper case, `index.html`, unknown parameters, tracking or
  session IDs in internal links, filter and sort combinations.
- **hreflang** **(probe for codes and self-reference):** self-reference and return tags on every member;
  ISO 639-1 language with optional ISO 3166-1 region (`en-GB`, not `en-UK`; `ja`, not `jp`); absolute
  URLs; canonical members only; targets return 200; HTML and sitemap annotations agree. `x-default` is
  useful, not required. Fetch raw HTML — Markdown converters drop `<link rel=alternate>`.

## 6. Discovery

- **Sitemaps** **(probe samples them):** only canonical, indexable 200 URLs; at most 50,000 URLs or
  50 MB uncompressed per file; `lastmod` is the last meaningful change, and the same value on nearly
  every URL means a build stamp Google will ignore. `priority` and `changefreq` are ignored.
- Compare both directions: sitemap URLs that fail, and indexable pages missing from the sitemap.
- **Pagination:** each page has its own loadable URL with real links between pages and a
  self-canonical; `?page=9999` returns 404. `rel=next/prev` is not used by Google — its absence is
  not a finding.
- **Orphans and depth:** key pages within three clicks, with contextual body links (nav and footer
  counted separately).
- **Crawl budget** matters only for very large or fast-changing sites (roughly a million URLs, or tens of
  thousands changing daily). `noindex` does not save crawling; disallow, removal or not generating the
  URL does.

## 7. Migrations

Inventory every URL that earns anything — old sitemap, routes in the repo, 16 months of Search Console
pages, URLs with backlinks, analytics landing pages. Map one to one, collapse chains to one hop, send
content with no equivalent to 410 rather than the home page. Verify the whole map on staging and again
on production until it reports zero failures. Keep redirects at least a year — Google's site-move
guidance — and in practice permanently.
