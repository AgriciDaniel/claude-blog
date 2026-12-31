# MCP Integration Guide

Optional Model Context Protocol (MCP) server integrations that extend
`claude-blog` with live data from SEO platforms, analytics services, and
performance monitoring tools.

**Important**: `claude-blog` works fully without any MCP servers. These
integrations are optional enhancements for teams that already use these
platforms.

---

## Overview

```
                    +---------------------------+
                    |      claude-blog          |
                    |    /blog commands          |
                    +------+----+----+----------+
                           |    |    |
              +------------+    |    +------------+
              |                 |                  |
              v                 v                  v
  +-----------------+  +----------------+  +------------------+
  | DataForSEO MCP  |  | Built-in       |  | Custom MCP       |
  | (Recommended)   |  | Google tools   |  | Servers          |
  |                 |  |                |  |                  |
  | - SERP data     |  | - GSC          |  | - Analytics      |
  | - Keywords      |  | - PageSpeed    |  | - CMS APIs       |
  | - Backlinks     |  |                |  | - Custom data    |
  | - On-page       |  |                |  |                  |
  | - Domain data   |  |                |  |                  |
  | - Content       |  |                |  |                  |
  | - AI Optim.     |  |                |  |                  |
  +-----------------+  +----------------+  +------------------+
```

---

## DataForSEO MCP (Recommended)

**DataForSEO is the recommended MCP integration for `claude-blog`.** It provides
a single unified API covering SERP data, keyword research, backlink analysis,
on-page auditing, domain analytics, content analysis, and AI optimization,
consolidating several third-party research workflows. Search Console owner data, GA4 analytics, and PageSpeed measurements remain distinct inputs with their own access and semantics.

### What It Enables

| Feature | Without DataForSEO MCP | With DataForSEO MCP |
|---------|----------------------|---------------------|
| SERP analysis | WebSearch only | Live Google/Bing/Yahoo SERP with all features (AI Overviews, PAA, etc.) |
| Keyword research | Not available | Search volume, CPC, competition, keyword difficulty, search intent |
| Backlink analysis | Not available | Referring domains, anchor text, spam score, new/lost links |
| On-page auditing | Manual review | Automated crawl, meta tags, Core Web Vitals, Lighthouse scores |
| Domain analytics | Not available | Technology detection, WHOIS data, competitor domain analysis |
| Content analysis | Quality scoring only | Sentiment analysis, keyword density, content quality scoring |
| AI optimization | GEO content audit | LLM mention tracking, ChatGPT scraping, AI visibility metrics |
| Competitor research | WebSearch only | Ranked keywords, traffic estimation, content gap analysis |

### Enhanced Workflows

**`/blog brief` with DataForSEO data**:

Content briefs include real keyword metrics from DataForSEO Labs:

```
Target Keywords (DataForSEO Labs)
- Primary: "kubernetes monitoring" - 2,400/mo, KD 45, Intent: informational
- Secondary: "k8s observability" - 890/mo, KD 32, Intent: informational
- Question: "how to monitor kubernetes" - 720/mo, KD 28

Competitor SERP Analysis
| Position | Domain              | Backlinks | Word Count |
|----------|---------------------|-----------|------------|
| #1       | competitor-a.com    | 142       | 3,200      |
| #2       | competitor-b.com    | 89        | 2,800      |
| #3       | competitor-c.com    | 67        | 4,100      |
```

**`/blog strategy` with DataForSEO data**:

Strategy documents gain competitive intelligence:

```
Domain Comparison (DataForSEO Labs)
| Domain           | Organic Traffic | Keywords | Backlinks | Rank |
|------------------|----------------|----------|-----------|------|
| competitor-a.com | 45,000/mo      | 2,340    | 12,400    | 52   |
| competitor-b.com | 28,000/mo      | 1,200    | 8,900     | 47   |
| your-site.com    | 3,200/mo       | 380      | 1,100     | 31   |

Content Gap: 234 keywords where competitors rank but you don't
```

**`/blog geo` with DataForSEO AI Optimization data**:

AI citation audits include LLM visibility metrics:

```
AI Visibility Report (DataForSEO AI Optimization)
| Metric              | Value | Notes                    |
|---------------------|-------|--------------------------|
| LLM mentions        | 12    | Across ChatGPT, Gemini  |
| AI Overview present | Yes   | For 3/5 target keywords  |
| Brand sentiment     | 0.72  | Positive                 |
| Citation URLs       | 4     | Directly cited pages     |
```

### Configuration

**One-command install (recommended):**

Load credentials from a local secret file first so they are not written inline:

```bash
set -a
. ~/.config/dataforseo.env
set +a
```

```bash
claude mcp add dataforseo \
  --env DATAFORSEO_USERNAME="${DATAFORSEO_USERNAME}" \
  --env DATAFORSEO_PASSWORD="${DATAFORSEO_PASSWORD}" \
  -- npx -y dataforseo-mcp-server
```

**Or remote server (no local install needed):**

```bash
DATAFORSEO_BASIC_AUTH="$(printf '%s:%s' "$DATAFORSEO_USERNAME" "$DATAFORSEO_PASSWORD" | base64 | tr -d '\n')"
claude mcp add --transport http dataforseo https://mcp.dataforseo.com/http \
  --header "Authorization: Basic ${DATAFORSEO_BASIC_AUTH}"
```

**Or add to `~/.claude/settings.json` manually:**

```json
{
  "mcpServers": {
    "dataforseo": {
      "command": "npx",
      "args": ["-y", "dataforseo-mcp-server"],
      "env": {
        "DATAFORSEO_USERNAME": "${DATAFORSEO_USERNAME}",
        "DATAFORSEO_PASSWORD": "${DATAFORSEO_PASSWORD}",
        "ENABLED_MODULES": "SERP,KEYWORDS_DATA,ONPAGE,DATAFORSEO_LABS,BACKLINKS,DOMAIN_ANALYTICS,BUSINESS_DATA,CONTENT_ANALYSIS,AI_OPTIMIZATION"
      }
    }
  }
}
```

### Best Practices

1. **Store credentials in environment variables** (not in settings.json):
   ```bash
   # Store DATAFORSEO_USERNAME and DATAFORSEO_PASSWORD in this 0600 file.
   chmod 600 ~/.config/dataforseo.env
   set -a
   . ~/.config/dataforseo.env
   set +a
   ```

2. **Use field filtering** to reduce token usage (~75%):
   Create a field config JSON file and set `FIELD_CONFIG_PATH`:
   ```json
   {
     "env": {
       "FIELD_CONFIG_PATH": "/path/to/dataforseo-field-config.json"
     }
   }
   ```
   A comprehensive field config is available in the repository at
   `skills/seo/dataforseo-field-config.json` (if using the companion `/seo` skill).

3. **Enable only the modules you need** via `ENABLED_MODULES` to reduce
   available tools and improve response relevance.

### Available Modules

| Module | What It Provides |
|--------|-----------------|
| `SERP` | Live Google/Bing/Yahoo search results with all SERP features |
| `KEYWORDS_DATA` | Search volume, CPC, competition from Google Ads |
| `DATAFORSEO_LABS` | Keyword research, domain analysis, competitor data |
| `BACKLINKS` | Backlink profiles, referring domains, anchor text |
| `ONPAGE` | Website crawling, meta analysis, Core Web Vitals, Lighthouse |
| `DOMAIN_ANALYTICS` | Technology detection, WHOIS records |
| `BUSINESS_DATA` | Google Maps listings, reviews, business info |
| `CONTENT_ANALYSIS` | Brand citations, sentiment analysis, phrase trends |
| `AI_OPTIMIZATION` | LLM mention tracking, ChatGPT scraping, AI keyword discovery |

### Setup Requirements

1. [DataForSEO account](https://l.dataforseo.com/4wk8EMo) with API credentials (paid partnership)
2. Node.js 18+ (for `npx dataforseo-mcp-server`)
3. API username and password from the DataForSEO dashboard

---

## Nano Banana MCP - AI Image Generation (Legacy / Deprecated Route)

> **Important (2026-06-25 shutdown):** The pinned `@ycse/nanobanana-mcp@1.1.1`
> package only accepts preview model IDs (`gemini-3.1-flash-image-preview` and
> `gemini-3-pro-image-preview`) that Google shut down on 2026-06-25. For active
> Gemini image generation, use the direct API path (`scripts/generate_hero.py`
> with `GOOGLE_AI_API_KEY` and `--allow-paid`, default model
> `gemini-nano-banana-2.1`). Keep the legacy MCP setup below only if testing an
> upgraded MCP server that supports stable model IDs.

**When an active image generation path is configured**, `/blog write` and `/blog rewrite` can generate custom hero images,
inline illustrations, and social preview cards via Gemini, in addition to stock
photo sourcing from Pixabay/Unsplash/Pexels.

### What It Enables

| Feature | Without nanobanana-mcp | With nanobanana-mcp |
|---------|----------------------|---------------------|
| Hero/cover images | Stock photos only | Stock photos + AI-generated custom images |
| Inline illustrations | Stock photos only | Stock photos + topic-specific AI illustrations |
| OG/social cards | Stock photo crop | Custom AI-generated social preview images |
| Image editing | Not available | Edit existing blog images (crop, enhance, restyle) |
| Standalone use | Not available | `/blog image generate <idea>` for any image need |

### Configuration

The setup script writes to Claude Code's user-private global settings by
default (safer; never reaches git). To use project-local `.mcp.json`, opt in
with `--project` (the script will refuse to write a literal key into a
tracked file).

```bash
# Recommended: writes ~/.claude/settings.json (user-private, mode 0600)
python3 skills/blog-image/scripts/setup_image_mcp.py --key-file /path/to/key.txt   # or omit for an interactive prompt

# Project-local (env-expansion only, NEVER stores literal key)
python3 skills/blog-image/scripts/setup_image_mcp.py --key-file /path/to/key.txt --project
# Then export the key in your shell so the env-expansion resolves:
export GOOGLE_AI_API_KEY="your-key-from-aistudio.google.com"
```

Create an API key at: https://aistudio.google.com/apikey (image generation is billed on the Gemini API paid tier)

> **Security**: `.mcp.json` is gitignored as of 2026-04-27. A tracked
> `.mcp.example.json` template lives alongside. The setup script pins the
> nanobanana-mcp package version (`@ycse/nanobanana-mcp@1.1.1`) to mitigate
> supply-chain risk on `npx -y` auto-update.

### Verify Setup

```bash
python3 skills/blog-image/scripts/validate_image_setup.py
```

### Requirements

- Node.js 18+ (for `npx`)
- Google AI API key with access to the selected model. Quotas vary by model, project and tier; check [active limits in AI Studio](https://ai.google.dev/gemini-api/docs/rate-limits) before a run (reviewed 2026-10-07).

---

## Built-in Google Integrations

`/blog google` adds free first-party data from Google alongside DataForSEO. It
needs your own Google credentials, but no MCP server.

## Google Search Console (built in)

### What It Enables

| Feature | Without Search Console | With Search Console |
|---------|----------------|--------------|
| Content decay detection | Manual check | Clicks and impressions per page, to compare between periods |
| Keyword tracking | Not available | Live keyword rankings and CTR data |
| Query analysis | Not available | Actual search queries driving traffic |
| Freshness scheduling | Time-based (30 days) | Data-driven (based on actual performance drops) |

### Enhanced Workflows

**`/blog audit` with GSC data**:

Instead of scoring posts only on content quality, the audit can incorporate
actual performance data:

```
Blog Audit: 47 Posts Analyzed

| Post              | Quality | Traffic (QoQ) | CTR    | Action          |
|-------------------|---------|---------------|--------|-----------------|
| ai-search-guide   | 85/100  | -35%          | 1.2%   | Content decay!  |
| kubernetes-setup   | 72/100  | +12%          | 3.1%   | Quality fixes   |
| react-patterns     | 91/100  | -5%           | 4.2%   | Monitor         |
```

**`/blog calendar` with GSC data**:

Editorial calendars can prioritize updates based on actual traffic decay
rather than arbitrary 30-day cycles:

```
Freshness Update Queue (Data-Driven)
| Post              | Last Updated | Traffic Change | Priority |
|-------------------|-------------|----------------|----------|
| ai-search-guide   | 45 days ago | -35% QoQ       | Critical |
| seo-strategy      | 60 days ago | -22% QoQ       | High     |
| blog-writing-tips  | 30 days ago | +5% QoQ        | Low      |
```

### Setup

No MCP server is needed. Search Console access is built into `claude-blog`:

```
/blog google setup            # check or configure credentials
/blog google gsc <property>   # clicks, impressions, CTR and position
/blog google inspect <url>    # index status of one URL
```

**Setup requirements**:
1. Google Cloud project with Search Console API enabled
2. OAuth credentials or service account key
3. Site verified in Google Search Console

Earlier versions of this guide named an npm package, `@anthropic/gsc-mcp-server`,
that does not exist. If you added a `google-search-console` entry for it under
`mcpServers`, remove that entry.

---

## PageSpeed Insights (built in)

### What It Enables

| Feature | Without PageSpeed | With PageSpeed |
|---------|----------------|-------------|
| Core Web Vitals | Not available | LCP, CLS, INP measurements |
| TTFB monitoring | Not available | Server response time (critical for AI crawlers) |
| Performance scoring | Not available | Lighthouse performance score |
| AI crawl readiness | Manual check | Automated TTFB < 200ms verification |

### Enhanced Workflows

**`/blog geo` with PageSpeed data**:

AI citation audits can include technical performance checks:

```
AI Crawler Readiness
| Metric   | Value  | Target  | Status |
|----------|--------|---------|--------|
| TTFB     | 145ms  | < 200ms | Pass   |
| LCP      | 2.1s   | < 2.5s  | Pass   |
| CLS      | 0.08   | < 0.1   | Pass   |
| JS-only? | No     | No      | Pass   |

Your pages are accessible to AI crawlers (GPTBot, ClaudeBot, PerplexityBot).
```

### Setup

No MCP server is needed. PageSpeed Insights is built into `claude-blog`:

```
/blog google setup              # check or configure the API key
/blog google pagespeed <url>    # Lighthouse scores plus real-user data
/blog google crux <url>         # real-user data only
```

**Setup requirements**:
1. Google Cloud project with PageSpeed Insights API enabled
2. API key from Google Cloud Console

Earlier versions of this guide named an npm package,
`@anthropic/pagespeed-mcp-server`, that does not exist. If you added a
`pagespeed` entry for it under `mcpServers`, remove that entry.

---

## How to Configure MCP Servers

MCP servers are configured in your Claude Code settings file. The location
depends on your setup:

### Settings File Location

| Platform | Path |
|----------|------|
| Linux/macOS | `~/.claude/settings.json` |
| Windows | `%USERPROFILE%\.claude\settings.json` |

### Adding an MCP Server

Edit `settings.json` to add MCP servers under the `mcpServers` key:

```json
{
  "mcpServers": {
    "server-name": {
      "command": "npx",
      "args": ["-y", "package-name"],
      "env": {
        "API_KEY": "your-key"
      }
    }
  }
}
```

### Verifying MCP Connection

After adding an MCP server:
1. Restart Claude Code
2. The MCP server should appear in available tools
3. Test with a simple query related to the server's function

### Environment Variables for API Keys

Never commit API keys to version control. Use environment variables:

```bash
# Add to ~/.bashrc or ~/.zshrc
export DATAFORSEO_USERNAME="your-username"
export DATAFORSEO_PASSWORD="your-password"
```

Then reference them in settings:

```json
{
  "mcpServers": {
    "dataforseo": {
      "command": "npx",
      "args": ["-y", "dataforseo-mcp-server"],
      "env": {
        "DATAFORSEO_USERNAME": "${DATAFORSEO_USERNAME}",
        "DATAFORSEO_PASSWORD": "${DATAFORSEO_PASSWORD}"
      }
    }
  }
}
```

---

## Example Workflows

### Content Decay Detection (GSC + Blog Audit)

Combine Google Search Console data with `claude-blog`'s quality scoring to
identify posts that need immediate attention:

```
1. /blog audit content/blog/        # Quality scores for all posts
2. /blog google gsc <property>      # QoQ traffic changes
3. Combined report identifies:
   - High quality but declining traffic  --> needs freshness update
   - Low quality and declining traffic   --> needs full rewrite
   - Low quality but stable traffic      --> optimize for AI citations
4. /blog calendar                    # Auto-prioritized update schedule
```

### Competitor-Informed Content Strategy (DataForSEO + Strategy)

Use DataForSEO data to ground your content strategy in competitive intelligence:

```
1. /blog strategy "your-niche"      # Base strategy from analysis
2. DataForSEO MCP provides:
   - Competitor keyword rankings
   - Content gap keywords
   - Backlink opportunities
3. Strategy document includes:
   - Data-backed pillar topics
   - Specific keyword targets with volume/difficulty
   - Competitor weakness mapping
4. /blog calendar                    # Execution plan with keyword targets
```

### Performance-Optimized GEO Audit (PSI + GEO)

Validate both content quality and technical readiness for AI crawlers:

```
1. /blog geo content/blog/post.mdx  # Content-level GEO audit
2. /blog google pagespeed <url> provides:
   - Server response time (target < 200ms)
   - Lighthouse performance score
   - Core Web Vitals scores
3. Combined report covers:
   - Content optimization (answer-first, freshness, FAQ)
   - Technical optimization (TTFB, SSR, robots.txt)
   - AI crawler accessibility verification
```

---

## Roadmap

| Integration | Status | Priority |
|------------|--------|----------|
| Nano Banana (Gemini) | **Available** | AI image generation for blog content |
| DataForSEO | **Available** | Recommended: covers SERP, keywords, backlinks, on-page, domain, content, AI optimization |
| Google Search Console | **Available** (via `/blog google gsc`) | First-party traffic/CTR data |
| Google Analytics (GA4) | **Available** (via `/blog google ga4`) | Organic traffic reports |
| WordPress REST API | Future | Low |
| Contentful / Sanity CMS | Future | Low |

Community contributions for MCP server implementations are welcome.
See [CONTRIBUTING.md](../.github/CONTRIBUTING.md) for guidelines.
