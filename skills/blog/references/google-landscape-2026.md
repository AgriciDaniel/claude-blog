# Google Search Landscape 2026

Verified against Google-owned sources on 2026-12-15. The machine-readable
source of truth is `data/google-updates.json`. This reference contains only
Google-confirmed events, documented product behavior, and explicit operational
inferences. It intentionally excludes unsourced market-share, CTR, recovery,
winner, and penalty claims.

## Evidence Boundary

Use these labels when applying this reference:

| Label | Meaning | Allowed use |
|------|---------|-------------|
| Confirmed | A Google-owned source directly supports the fact | Guidance within the documented scope |
| Pending observation | Google confirms an event, but not its effect on a site | Monitoring and comparison planning only |
| Data anomaly | Google confirms a reporting defect | Exclude or annotate the affected measurement window |
| Source conflict | Current Google-owned pages disagree | Cite both and verify in the affected account |
| Inference | A recommendation follows from confirmed facts but is not Google's wording | Label it and keep it reversible |

Product announcements are product context, not ranking factors. Update dates do
not prove why a site gained or lost visibility.

## December 2026 Baseline

The latest completed ranking event is the December 2026 spam update, which
rolled out worldwide from December 8 to December 9, 2026. The November 2026 core
update rolled out from November 10 to November 24, 2026, when Google also
preannounced a December 2026 core update scheduled for release in December
2026 (focused on understanding relevant content, including longer, more complex
questions, and improving personalized results when personalization is on).

Sources:
https://status.search.google.com/incidents/heo3hA3QQ3rnMjqxFW5z
https://status.search.google.com/incidents/WLxcJyC6jMWMfryxsKMc
https://status.search.google.com/incidents/AXrqxXXdtSjj3672ux7X
https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history
https://status.search.google.com/incidents.json

Treat any property-level impact as pending observation. Google's core-update
analysis guidance says to wait a full week after rollout before comparison.
December 1, 2026 was therefore the earliest complete comparison date for the
November 2026 core update, and December 16, 2026 is the earliest for the
December spam update. The preannounced December 2026 core update had not started
as of December 15; watch for overlap once it begins. The September 2026 spam
update (September 24 to October 8) is a closed prior window.

Source:
https://developers.google.com/search/docs/appearance/core-updates

## 2026 Confirmed Ranking Timeline

| Event | Confirmed dates | Operational treatment |
|------|-----------------|-----------------------|
| February 2026 Discover update | February 5 to February 27 | Analyze Discover separately from Web Search |
| March 2026 spam update | March 24 to March 25 | Check spam-policy exposure only when local evidence exists |
| March 2026 core update | March 27 to April 8 | Use the documented post-update comparison procedure |
| May 2026 core update | May 21 to June 2 | Keep event timing separate from causation |
| June 2026 spam update | June 24 to June 26 | Do not infer a policy category from the rollout alone |
| August 2026 spam update | August 18 to August 21 | Compare against the closed window; do not merge it with the September event |
| September 2026 spam update | September 24 to October 8 | Closed window (earliest clean comparison was October 15); keep separate from November |
| November 2026 core update | November 10 to November 24 | Comparable since December 1; keep separate from the December events |
| December 2026 spam update | December 8 to December 9 | Keep impact pending until at least December 16 |
| December 2026 core update | Preannounced November 24 (scheduled Dec 2026) | Pending start; track on the Search Status Dashboard |

Source history:
https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history

## Post-Update Analysis

Use Google's documented procedure:

1. Confirm that the rollout has finished.
2. Wait at least one full week.
3. Compare a post-update week with a week before rollout.
4. Analyze Web Search, Images, Video mode, and News separately.
5. Distinguish small movement from a large, sustained drop.
6. Avoid quick fixes and mass deletion.
7. Check technical, policy, and editorial evidence before naming a cause.

Sources:
- https://developers.google.com/search/docs/appearance/core-updates
- https://developers.google.com/search/docs/ranking (Ranking Hub, published 2026-11-24)

## Content Update and Pruning Lifecycle

Apply Google's documented lifecycle rules whenever updating, consolidating, or
retiring blog content:

- **Byline dates (`publication-dates`):** Display a clear, prominent user-visible
  date ("Published" / "Last updated") matching ISO 8601 `datePublished` and
  `dateModified` (with timezone when known). Keep `datePublished` static,
  update `dateModified` only after substantive changes to facts, methods, or
  recommendations, and remove competing secondary dates if Google picks the
  wrong date.
- **No fake freshness (`creating-helpful-content`):** Never bump dates, swap
  years, or make cosmetic wording/link edits just to look fresh.
- **Sitemap `<lastmod>` (`build-sitemap`):** Update `<lastmod>` only for
  significant changes (main content, structured data, or links), never on build
  timestamps or copyright-year bumps. Google ignores `<priority>` and
  `<changefreq>`.
- **Keep evergreen URLs stable (`url-structure`):** Do not rename slugs or put
  years in evergreen URLs when refreshing a post. Use hyphens, readable words,
  and consistent casing.
- **Consolidate with permanent redirects (`301-redirects`):** When merging
  overlapping posts, use server-side `301` or `308` redirects directly to the
  canonical target without redirect chains.
- **Deleting content is a last resort (`core-updates`):** Prune only when pages
  genuinely cannot be salvaged. Return `404` or `410` for intentional permanent
  removals, and do not abuse Search Console's Removals tool for routine 404
  cleanup.

Sources:
- https://developers.google.com/search/docs/appearance/publication-dates
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- https://developers.google.com/search/docs/crawling-indexing/url-structure
- https://developers.google.com/search/docs/crawling-indexing/301-redirects
- https://developers.google.com/search/docs/appearance/core-updates

## Search Console Measurement Anomalies

Google records these relevant 2026 logging defects:

- August 13: reduced reported Discover clicks and impressions, including
  reduced generative-AI Discover impressions where that report is available.
- August 13 through August 17: reduced reported impressions in the
  generative-AI Search performance report (restored per Google's August 21 note).
- November 9 through November 11: reduced reported impressions in the
  generative-AI Search performance report. Because this overlapped the
  November 10 core update start, do not treat it as a real visibility drop.

Google says these affected data logging only and cannot support a ranking-update
diagnosis.

Source:
https://support.google.com/webmasters/answer/6211453?hl=en

## Helpful Content, Spam, and E-E-A-T

Google recommends helpful, reliable, people-first content. Generative AI use is
not automatically a violation. Scaled content abuse concerns many pages created
primarily to manipulate rankings without adding value, regardless of whether
people, automation, or both produced them.

Sources:

- https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- https://developers.google.com/search/docs/essentials/spam-policies
- https://developers.google.com/search/docs/fundamentals/ai-optimization-guide

E-E-A-T is quality-rater language, not a published numeric Google ranking
factor. Use experience, expertise, authoritativeness, and trust as editorial
review lenses. Do not fabricate first-hand experience, credentials, testing,
statistics, reviews, or testimonials.

### Helpful-content page update (2026-10-05)

Google's helpful-content page shows "Last updated 2026-10-05 UTC" (fetched
2026-10-11). The Search Central updates log carries no matching entry, so that
date comes from the page itself. The page says:

- Evaluate content by Who, How, and Why. Why is described as perhaps the most
  important question.
- Add accurate authorship information, such as bylines, where readers might
  expect it.
- Fabricating creator profiles (AI-generated headshots, made-up names, false
  credentials) is a form of deception.
- Changing page dates to look fresh when the content has not substantially
  changed is listed as a warning sign.
- Ask whether the use of automation, including AI generation, is self-evident
  to visitors through disclosures or other ways.
- Trust is the most important E-E-A-T aspect, and E-E-A-T itself is not a
  specific ranking factor.

Operational reading (inference): publish `dateModified` only after a
substantive edit, use only real author profiles, and disclose AI assistance
where readers would expect to know.

Related Search Central entries, verified from the updates log and the pages
themselves through 2026-12-15:

- 2026-12-10: Quality Rater Guidelines revised; see `eeat-signals.md`.
- 2026-12-02: the AI features page now redirects to the AI optimization guide
  (https://developers.google.com/search/docs/fundamentals/ai-optimization-guide).
- 2026-11-24: `gen-ai-controls`
  (https://developers.google.com/search/docs/fundamentals/gen-ai-controls)
  distinguishes AI model training from RAG grounding and documents the Search
  Console `Settings > Search generative AI` control (separate from classic
  Search indexing and `Google-Extended`).
- 2026-11-24: `gen-ai-attribution-factuality`
  (https://developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality)
  explains query fan-out, grounding/corroboration, and inline/card/carousel
  links in AI Overviews and AI Mode.
- 2026-11-23: back-button hijacking FAQ added to Spam Policies
  (https://developers.google.com/search/docs/essentials/spam-policies#back-button-hijacking-faq).
- 2026-10-30: shared AI training control via IETF AIPREF announced
  (https://developers.google.com/search/blog/2026/10/ai-training-control); an
  opt-out without an explicit `Google-Extended` rule maps to disallowing
  `Google-Extended`.
- 2026-10-26: user-generated spam prevention
  (https://developers.google.com/search/docs/monitor-debug/prevent-abuse)
  advises `noindex` on posts from new users without reputation and on
  generated/shareable outputs not meant for Search, `rel="ugc"` or `nofollow`
  on untrusted links, and watching Page Indexing for unexpected spikes.
- 2026-10-01: the generative-AI content guide
  (https://developers.google.com/search/docs/fundamentals/using-gen-ai-content)
  says to fact-check AI output before publishing, to consider explaining how
  content was created, and that many pages generated without added value may
  violate the scaled content abuse policy.
- 2026-09-16: the Search profile badge guide
  (https://developers.google.com/search/docs/appearance/search-profiles) covers
  a badge that links readers to a claimed Search profile. It states no ranking
  effect for the badge.

## Structured Data

Recommend structured data only when the visible page supports it and the type
is eligible for the intended Google Search feature.

- FAQ rich results are no longer shown in Google Search. FAQPage can remain
  schema.org-valid, but it provides no Google rich-result or documented
  generative-AI advantage.
- QAPage is for a page focused on one question where users can submit answers.
- PracticeProblem is no longer shown in Google Search.
- Dataset markup is for Dataset Search, not ordinary Google Search results.
- JavaScript-generated structured data can be processed when it appears in the
  rendered DOM and matches visible content.

Sources:

- https://developers.google.com/search/updates
- https://developers.google.com/search/docs/appearance/structured-data/generate-structured-data-with-javascript
- https://developers.google.com/search/docs/appearance/structured-data/search-gallery

### Review Integrity

Google's July 24 review snippet guidance says not to include fake reviews or
incentivized reviews without clear and prominent disclosure. Review content and
ratings in structured data must be visible to users, and aggregate ratings must
not be copied from other websites.

Source:
https://developers.google.com/search/docs/appearance/structured-data/review-snippet

Schema validation proves syntax and eligibility fields. It does not prove that
a review, reviewer, rating, or experience is authentic.

## Search Console Generative-AI Reports

Google announced separate Search and Discover generative-AI reports on June 3,
initially for a subset of properties. Its August 31 update says the insights
have rolled out to all websites worldwide. Clicks and average CTR were added on
December 1. Individual queries are not shown; do not promise them. No supported Search Console API endpoint is documented for the dedicated
reports, so API tooling must report the capability as unavailable rather than
synthesize it.

Source:
https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports

Standard Search Analytics includes AI-feature activity under Google's normal
aggregation rules. It does not isolate AI Overviews or AI Mode.

## Platform Properties

Search Central's July 29 announcement says platform properties for Instagram,
TikTok, X, and YouTube are globally available to everyone. The current Search
Console Help page still says gradual rollout. This is a source conflict.

Sources:

- https://developers.google.com/search/blog/2026/07/platform-properties-social-video-guide
- https://support.google.com/webmasters/answer/17148418?hl=en-GB

Verify account availability. Do not claim that the current Search Console API
or `/blog google gsc` retrieves the dedicated platform reports.

## Favorites (formerly Preferred Sources)

Google renamed preferred sources to favorites on December 1, 2026. It is
reader-controlled audience development, not a general
ranking signal. It works at domain or subdomain level, not subdirectory level.
Google documents standard and custom interactive buttons plus a non-JavaScript
deeplink; custom designs should now say "Add to favorites". The action must
remain user-triggered.

Source:
https://developers.google.com/search/docs/appearance/favorites

## Discover

Discover requires no special structured data. Use useful, original, timely,
non-sensational content and relevant, representative images. Google's preferred
image guidance calls for at least 1200px width, more than 300,000 pixels, and
large-image preview eligibility.

Source:
https://developers.google.com/search/docs/appearance/google-discover

## Crawl, Navigation, and Snippets

- Googlebot processes the first 2MB of supported files and the first 64MB of
  PDFs, measured uncompressed. Keep critical metadata and primary content
  before the cutoff. This is not a ranking factor.
- Back-button hijacking requires deceptive behavior (see Spam Policies FAQ,
  updated 2026-11-23). Normal History API use is not a violation by syntax alone.
- Content targeted by a Read more deep link should remain visible and retain
  its hash on load.
- CDN migrations (2026-11-11): monitor edge cache misses so origin servers are
  not overloaded, and verify CDN bot protection does not block Googlebot.
- Traffic attribution (2026-11-12): combine `HTTP Referer` headers with Search
  Console to identify Google Search traffic.

Sources:

- https://developers.google.com/search/docs/crawling-indexing/googlebot
- https://developers.google.com/search/blog/2026/04/back-button-hijacking
- https://developers.google.com/search/docs/essentials/spam-policies#back-button-hijacking-faq
- https://developers.google.com/search/docs/appearance/snippet
- https://developers.google.com/search/blog/2026/11/crawling-cdn
- https://developers.google.com/search/docs/monitor-debug/identify-google-search-traffic

## Canonical Reevaluation

After a material canonicalization fix, Google may keep a URL in the duplicate
cluster for up to two weeks. When the implementation is correct and still
inside that window, report `PENDING_REEVALUATION`. Request Indexing is
quota-limited and should be reserved for important URLs.

Source:
https://developers.google.com/search/docs/crawling-indexing/canonicalization-troubleshooting

## Google Ads Keyword Planning

Google Ads API moved to a twice-monthly release cadence with v26 (October 14,
2026), v26.1 (October 28, 2026), v26.2 (November 11, 2026), and v26.3 (December 9,
2026). v25.x remains
supported through August 2027 and v26.x through November 2027. Verify minimum
Python client-library versions on the sunset-dates page before bumping pins.

Sources:

- https://developers.google.com/google-ads/api/docs/release-notes
- https://developers.google.com/google-ads/api/docs/sunset-dates

Keyword Planner competition represents advertiser competition, not organic SEO
difficulty. Account eligibility and developer-token access are separate from
package compatibility. Test client and request construction offline before any
credentialed call.

## Cost and Authorization Boundary

Most implemented integrations have no usage fee within their documented
quotas. Cloud Natural Language requires billing and can incur charges after its
free monthly tier. Google Ads requires account and developer-token access.
Never enable billing or make a paid request without explicit user approval.

Sources:

- https://cloud.google.com/natural-language/pricing
- https://developers.google.com/google-ads/api/docs/access-levels

## Refresh Procedure

Maintainer steps, run against a trusted checkout of this repository (`<repo-root>` is
its absolute path):

1. Run `python3 "<repo-root>/scripts/check_google_currentness.py" --root "<repo-root>" --json`.
2. Review all manual sources in `data/google-updates.json`.
3. Add only claims directly supported by the cited source.
4. Keep source conflicts and pending impact explicit.
5. Run `python3 "<repo-root>/scripts/sync_google_updates.py" --root "<repo-root>"`.
6. Run the Google ledger tests and repository release gates.

The automated checker reports new source dates and stale reviews. It never
creates guidance, changes scoring, or decides what an update targeted.
