---
type: spoke
title: "2026 Google Update Timeline"
domain: "Google Update Monitoring"
status: active
created: 2026-07-06
updated: 2026-10-07
tags: [monitoring, google-updates, active]
source_urls:
  - "https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history"
  - "https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports"
  - "https://developers.google.com/search/docs/fundamentals/ai-optimization-guide"
  - "https://developers.google.com/search/docs/essentials/spam-policies"
  - "https://status.search.google.com/incidents/LEubPCm2octf2uMqCFKE"
  - "https://support.google.com/webmasters/answer/6211453?hl=en"
  - "https://developers.google.com/search/updates"
---

# 2026 Google Update Timeline

## 2026 Google Update Timeline Distinct Job

This spoke summarizes confirmed 2026 Google-owned ranking incidents and Search documentation changes aligned with `brain/data/google-updates.json` (`last_verified: 2026-12-15`). It anchors the current update memory for [[Google Algorithm Update Ledger]]. It does not claim a client impact, and it does not convert every Search documentation change into a ranking update.

## Inputs Specific To The 2026 Timeline

- Search Status Dashboard entries for ranking or Discover rollouts.
- Search Central documentation changes that alter advisory guidance for blogs.
- Historical `data/google-updates.json` IDs plus reviewed official source-ledger evidence for current facts; an old local ID is not a new official review.
- Route decisions for core review, spam review, AI-search watch, or schema watch.

## Decisions 2026 Google Update Timeline Must Record

The 2026 record separates three lanes: ranking updates, spam enforcement, and Search documentation or product reporting. A ranking lane can trigger impact review. A documentation lane updates guidance. A product-reporting lane changes measurement planning. Mixing those lanes would make the brain overreact to routine documentation updates.

## 2026 Google Update Timeline Update Entry Table

| 2026 decision | Required input | Source IDs | Evidence state | Owner | Next action |
|---|---|---|---|---|---|
| February Discover update | Confirm Discover surface and rollout length | `g-update-2026-02-05-february-2026-discover-update`, `g-status-dashboard` | CONFIRMED | Monitoring owner | Keep separate from web-search core analysis. |
| March spam update | Record short spam rollout before policy screening | `g-update-2026-03-24-march-2026-spam-update`, `g-spam-policies` | CONFIRMED | Spam reviewer | Check scaled content, redirects, cloaking, and abuse categories. |
| March core update | Preserve first 2026 core event boundary | `g-update-2026-03-27-march-2026-core-update`, `g-ranking-history` | CONFIRMED | SEO lead | Start impact review after the completion date, not during rollout. |
| FAQ rich result retirement | Treat as schema guidance, not a ranking incident | `g-update-2026-05-07-faq-rich-results-retired`, `g-search-gallery` | CONFIRMED | Schema reviewer | Route to [[Schema Deprecation Watch]] and [[Blog Schema Stack]]. |
| Generative AI guidance | Record that standard SEO remains the route for Google AI features | `g-update-2026-05-15-new-generative-ai-optimization-guide`, `g-ai-opt-guide` | CONFIRMED | AI search owner | Remove special-file or special-markup claims from briefs. |
| May core update | Record second 2026 core update and completion boundary | `g-update-2026-05-21-may-2026-core-update`, `g-update-2026-06-02-may-2026-core-update-complete` | CONFIRMED | SEO lead | Compare page groups after the rollout window closes. |
| Generative AI performance reports | June 3 initial subset announcement, updated August 31 to worldwide rollout | `g-update-2026-06-03-search-console-search-generative-ai-performance-reports`, `g-genai-reports` | CONFIRMED | Data owner | Add report-availability checks to [[Google Data Integrations]]. |
| June spam update | Confirm this historical spam rollout before relating an impact window | `g-update-2026-06-24-june-2026-spam-update`, `g-status-dashboard` | CONFIRMED | Spam reviewer | Open [[Spam Update Response Playbook]] only for plausible policy risk. |
| Review snippet integrity | Keep fake and undisclosed incentivized reviews out of pages and markup | `review-snippet-integrity-2026-07-24` | CONFIRMED guidance | Schema reviewer | Require visible review evidence and prominent incentive disclosure. |
| Platform property availability | Preserve the conflict between Search Central and Help Center availability wording | `search-console-platform-properties-2026-07-29` | SOURCE CONFLICT | Data owner | Verify the actual account and do not promise API support. |
| Search Console logging anomalies | Exclude or annotate affected August and November reporting windows | `gsc-reporting-anomalies-2026-08-13`, `gsc-reporting-anomaly-2026-11-09` | CONFIRMED data anomaly | Data owner | Annotate the August 13-17 defect (restored August 21) and November 9-11 generative-AI Search logging error (overlapping the November 10 core start); do not treat either as real traffic loss. |
| August spam update | Record the global August 18 through August 21 rollout without inventing targets | `ranking-august-2026-spam` | CONFIRMED event, PENDING OBSERVATION | Monitoring owner | Historical closed window; keep separate from the September 2026 spam update and require actual property evidence for impact. |
| Google Ads API release sequence | v25.1 (August 19), v25.2 (September 23), v26 (October 14), v26.1 (October 28), and v26.2 (November 11); v25.x supported until August 2027, v26.x until November 2027 | `google-ads-api-v25-1-2026-08-19`, `google-ads-api-v25-2-2026-09-23`, `google-ads-api-v26-2-2026-11-11` | CONFIRMED API currentness | Integration owner | Check language-client compatibility offline before upgrading; a supported client does not authorize live account requests. |
| Third-party tool boundary | Verify vendor ranking claims before they enter recommendations | `g-update-2026-06-05-guidance-on-third-party-seo-tools-services-and-advice` | CONFIRMED guidance | Reviewer | Send unsupported tool claims to [[Unverified Volatility Quarantine]]. |
| Product structured-data July note | Keep product documentation changes out of ranking-incident rows | `g-search-docs-updates-2026-07-07-product-structured-data`, `g-merchant-listing-sd` | CONFIRMED docs | Schema reviewer | Route eligible product cases to [[Schema Deprecation Watch]]. |
| September spam update | Global, all-language spam rollout from September 24 to October 8 (no targets published) | `ranking-september-2026-spam`, `g-ranking-history`, `g-status-dashboard` | CONFIRMED event, PENDING OBSERVATION | Monitoring owner | Closed window (earliest full post-rollout week comparison was October 15); keep separate from the November core update. |
| EEA site-reputation enforcement | August 28 announcement, effective August 30, changes manual-action effects by searcher region | `g-site-reputation-eea-2026-08-28`, `g-spam-policies` | CONFIRMED regional scope | Governance owner | Keep EEA caveats in current third-party-content advice. |
| October and November Search docs | Ranking Hub, `gen-ai-controls`, `gen-ai-attribution-factuality`, back-button hijacking FAQ, Search Analytics API expansion (`brandedClassification`, `webMultimodal`, `filterLists`), IETF AIPREF shared AI training token, CDN crawling, and Search traffic attribution | `search-docs-ranking-hub-2026-11-24`, `search-docs-gen-ai-controls-2026-11-24`, `search-docs-gen-ai-attribution-2026-11-24`, `search-docs-back-button-hijacking-faq-2026-11-23`, `gsc-search-analytics-api-expansion-2026-11-16`, `search-blog-ai-training-control-aipref-2026-10-30` | CONFIRMED docs | Technical and GEO owners | Apply as documentation and API guidance; do not treat documentation updates as ranking events. |
| November core update | Rolled out November 10 to November 24, 2026 | `ranking-november-2026-core`, `g-ranking-history`, `g-status-dashboard` | CONFIRMED event, PENDING OBSERVATION | SEO lead | Earliest complete post-rollout comparison date is December 1, 2026; watch for overlap with the preannounced December core update. |
| December core update preannouncement | Preannounced November 24, 2026 for scheduled December 2026 release | `ranking-december-2026-core-preannouncement`, `g-status-dashboard` | CONFIRMED event, PENDING OBSERVATION | SEO lead | Pending start; keep impact pending until rollout starts, completes, and one full post-rollout week passes. |
| December spam update | Global, all-language spam rollout from December 8 to December 9, 2026 (no targets published) | `ranking-december-2026-spam`, `g-ranking-history`, `g-status-dashboard` | CONFIRMED event, PENDING OBSERVATION | Monitoring owner | Earliest full post-rollout comparison date is December 16; keep separate from the November core update and the preannounced December core update. |
| December Search docs | Quality Rater Guidelines revision (December 10), AI features page folded into the AI optimization guide (December 2), preferred sources renamed favorites and clicks added to the generative AI reports (December 1) | `quality-rater-guidelines-2026-12-10`, `search-docs-ai-features-consolidated-2026-12-02`, `preferred-sources-renamed-favorites-2026-12-01`, `search-console-gen-ai-reporting-2026-12-01` | CONFIRMED docs | Technical and GEO owners | Apply as documentation guidance; do not treat documentation updates as ranking events. |

## Current Status Verified 2026-12-15

In `brain/data/google-updates.json` (`last_verified: 2026-12-15`), the latest completed ranking event is the December 2026 spam update, which rolled out from December 8 to December 9, 2026 (`ranking-december-2026-spam`); its earliest complete comparison date is December 16, 2026. Before it, the November 2026 core update rolled out from November 10 to November 24, 2026 (`ranking-november-2026-core`). Per Google's one-week post-rollout rule, December 1, 2026 was the earliest complete comparison date, and event timing never establishes site-level causation. On November 24, 2026 Google also preannounced a December 2026 core update scheduled for release in December 2026 (`ranking-december-2026-core-preannouncement`); it has not started or completed as of the `2026-12-15` verification date, and analysts should avoid mixing November and December comparison windows.

The September 2026 spam update began September 24 and was marked complete on Google's status dashboard as of October 8, 2026 (`ranking-september-2026-spam`, `g-ranking-history`, `g-status-dashboard`); its earliest post-rollout comparison date was October 15, and it remains a closed window separate from both the August 18-21 spam update (`ranking-august-2026-spam`) and the November core update. Search Console logged a November 9 through November 11, 2026 generative-AI Search impression logging error (`gsc-reporting-anomaly-2026-11-09`) that overlapped the November 10 core update start; like the August 13-17 defect restored on August 21 (`gsc-reporting-anomalies-2026-08-13`), this was a logging defect and not evidence of real traffic loss.

Google's June reporting announcement was updated on August 31 to say the insights had rolled out to all websites worldwide (`g-genai-reports`), while dedicated generative-AI UI reports still have no documented Search Console API endpoint (`gsc-search-analytics-api-expansion-2026-11-16`). Platform-property availability is a separate conflict between an announcement and Help Center wording, requiring an account check. Site-reputation manual-action effects differ for EEA searchers from August 30 (`g-site-reputation-eea-2026-08-28`); preserve the regional caveat in current spam advice.


## 2026 Google Update Timeline Operating Procedure

1. Check `g-ranking-history` and `g-status-dashboard` before adding any ranking event.
2. Use the event-specific `g-update-*` ID for the row that explains what changed.
3. Attach a route: core, spam, schema, AI search, data reporting, or quarantine.
4. Revisit the entry during monthly refresh and after any dashboard change.

## Current-Cycle Triage Example

An August 22 page-group drop arrives one day after the August spam rollout completed.
This timeline cites `ranking-august-2026-spam` for timing only.
The same review checks `g-spam-policies` before opening any spam route.
If the pages are original articles with no policy pattern, the route stays no-action.
If low-value generated variants exist, the case moves to [[Spam Update Response Playbook]].
The deliverable consumer is [[Content Decay Triage Register]].
It receives event ID, completion date, route, and local-evidence requirement.
It should output refresh, monitor, escalate, or no-action with a rollback trigger.

## 2026 Timeline Edge Cases

- Keeping the original June subset wording as current availability ignores the August 31 worldwide update in `g-genai-reports`; obtaining a property export still requires owner access.
- Naming an August spam target conflicts with `ranking-august-2026-spam`, which records event scope but no target profile.
- Treating August 13 through August 17 reporting loss as spam-update impact conflicts with `gsc-reporting-anomalies-2026-08-13`.
- Calling `g-search-docs-updates-2026-07-07-product-structured-data` a ranking update puts schema maintenance in the wrong lane.
- Using vendor-tool certainty after `g-update-2026-06-05-guidance-on-third-party-seo-tools-services-and-advice` should trigger quarantine.

## Related

- [[Google Algorithm Update Ledger]]
- [[AI Search Update Watch]]
- [[Schema Deprecation Watch]]
- [[Core Update Response Playbook]]
- [[Spam Update Response Playbook]]
- [[Update Impact Review]]
