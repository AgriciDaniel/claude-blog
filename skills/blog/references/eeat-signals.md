# Author E-E-A-T Requirements

## Contents

- [Named Author Attribution](#named-author-attribution)
- [Author Bio Structure](#author-bio-structure)
- [Author Page Requirements](#author-page-requirements)
- [Person Schema Properties](#person-schema-properties)
- [Experience Signal Markers](#experience-signal-markers)
- [Trust Indicators](#trust-indicators)
- [December 2026 QRG Key Principle](#december-2026-qrg-key-principle)
- [E-E-A-T Scoring Rubric](#e-e-a-t-scoring-rubric)
- [E-E-A-T Framing by Topic Risk](#e-e-a-t-framing-by-topic-risk)
- [E-E-A-T Signals by Content Type](#e-e-a-t-signals-by-content-type)

## Named Author Attribution

A named accountable author or editor is strongly preferred for every blog post.
Organization attribution is acceptable when the organization is the accountable
publisher and the page also exposes clear editorial ownership.

### Never Use

| Attribution | Problem |
|-------------|---------|
| "Admin" | No person, no trust |
| "Staff" | Indistinguishable from auto-generated |
| "Team" | No individual accountability |
| "Editor" | Not an author signal |
| No byline | Worst case: page appears authorless |

### Preferred

- Full real name (first + last)
- Crawlable author or profile page with a stable URL
- Same name used on social profiles linked via `sameAs`
- One author per post (co-authors acceptable with both named)

### Authorship Integrity (Google helpful-content page, updated 2026-10-05)

Source: https://developers.google.com/search/docs/fundamentals/creating-helpful-content
(Last updated 2026-10-05 UTC; see `google-landscape-2026.md` for the full
Who/How/Why summary and update-lifecycle rules).

- Use real, verifiable authorship (bylines and author pages where readers expect
  them). Fabricating creator profiles (AI headshots, invented names, false
  credentials) is a form of deception; when no individual author exists, credit
  the real publisher or editorial team.
- Update `dateModified` only after substantive content changes, disclose AI
  assistance where readers expect it (`using-gen-ai-content`, 2026-10-01), and
  treat E-E-A-T as an editorial integrity lens rather than a ranking factor.

---

## Author Bio Structure

2-3 sentences. The bio establishes E-E-A-T credentials, not a sales pitch.

### Formula

**Sentence 1**: [Name] is a [role/title] with [N years] experience in [domain].
**Sentence 2**: [Credential, employer, or notable achievement relevant to the topic].
**Sentence 3** (optional): [Specific focus area or what they write about].

### Good Examples

> Sarah Chen is a content strategist with 8 years of experience in B2B SaaS.
> She's led content programs at HubSpot and Drift, specializing in data-driven
> blog optimization.

> Marcus Rivera is a senior frontend engineer at Vercel. He maintains two
> open-source React component libraries with 12K+ combined GitHub stars and
> writes about performance patterns for production applications.

> Dr. Elena Vasquez is a clinical psychologist and researcher at Stanford
> Medical Center. She has published 23 peer-reviewed papers on cognitive
> behavioral therapy and digital mental health interventions.

### Bad Examples (Anti-Patterns)

> "John is passionate about helping businesses grow through innovative digital
> solutions.": Vague, no credentials, sounds like marketing copy.

> "Our team of experts delivers world-class content marketing services."
>: Not a person, promotional, no specific expertise.

> "Jane is the CEO of GrowthMax Inc., the leading AI-powered marketing
> platform.": Sales pitch disguised as bio.

---

## Author Page Requirements

Every named author should have a crawlable author or profile page. The URL path
can follow the site's existing information architecture.

### Page Must Include

| Element | Details |
|---------|---------|
| Full name (H1) | Same name used in bylines |
| Professional photo | Real photo, not avatar or stock |
| Extended bio | 100-200 words with credentials |
| Social links | LinkedIn, Twitter/X, personal site, GitHub (as relevant) |
| Article list | All published posts by this author, newest first |
| ProfilePage schema | JSON-LD with Person entity |

### ProfilePage Schema Example

```json
{
  "@context": "https://schema.org",
  "@type": "ProfilePage",
  "mainEntity": {
    "@type": "Person",
    "@id": "https://example.com/author/sarah-chen#person",
    "name": "Sarah Chen",
    "jobTitle": "Content Strategist",
    "description": "Content strategist with 8 years of experience in B2B SaaS, specializing in data-driven blog optimization.",
    "url": "https://example.com/author/sarah-chen",
    "image": "https://example.com/images/authors/sarah-chen.jpg",
    "sameAs": [
      "https://linkedin.com/in/sarahchen",
      "https://twitter.com/sarahchen",
      "https://sarahchen.com"
    ],
    "worksFor": {
      "@type": "Organization",
      "name": "Example Corp"
    },
    "alumniOf": {
      "@type": "CollegeOrUniversity",
      "name": "UC Berkeley"
    }
  }
}
```

---

## Person Schema Properties

The Person schema embedded in BlogPosting and on author pages.

The "This project" column is the house convention for author pages. Google's Article documentation recommends only `author.name` and `author.url`; the other properties are optional trust signals, not requirements.

| Property | This project | Description | Example |
|----------|----------|-------------|---------|
| `@type` | Yes | Always "Person" | `"Person"` |
| `@id` | Yes | Stable URI with fragment | `"https://example.com/author/sarah-chen#person"` |
| `name` | Yes | Full name | `"Sarah Chen"` |
| `jobTitle` | Yes | Current role | `"Content Strategist"` |
| `url` | Yes | Author page URL | `"https://example.com/author/sarah-chen"` |
| `image` | Yes | Headshot URL | `"https://example.com/images/authors/sarah-chen.jpg"` |
| `sameAs` | Yes | Array of social/profile URLs | `["https://linkedin.com/in/sarahchen"]` |
| `worksFor` | Recommended | Organization entity | `{"@type": "Organization", "name": "Example Corp"}` |
| `alumniOf` | Optional | Educational institution | `{"@type": "CollegeOrUniversity", "name": "UC Berkeley"}` |
| `description` | Recommended | Brief professional summary | `"B2B SaaS content strategist..."` |
| `knowsAbout` | Optional | Array of expertise topics | `["SEO", "content strategy", "B2B marketing"]` |

### Complete Person JSON-LD

```json
{
  "@type": "Person",
  "@id": "https://example.com/author/sarah-chen#person",
  "name": "Sarah Chen",
  "jobTitle": "Content Strategist",
  "url": "https://example.com/author/sarah-chen",
  "image": "https://example.com/images/authors/sarah-chen.jpg",
  "description": "Content strategist with 8 years of experience in B2B SaaS, specializing in data-driven blog optimization.",
  "sameAs": [
    "https://linkedin.com/in/sarahchen",
    "https://twitter.com/sarahchen",
    "https://sarahchen.com"
  ],
  "worksFor": {
    "@type": "Organization",
    "name": "Example Corp",
    "url": "https://example.com"
  },
  "alumniOf": {
    "@type": "CollegeOrUniversity",
    "name": "UC Berkeley"
  },
  "knowsAbout": ["SEO", "Content Strategy", "B2B SaaS Marketing"]
}
```

---

## Supported First-Hand Evidence

First-hand claims can add value only when they are true and supported by
methodology, measurements, screenshots, records, or other inspectable evidence.
Never add first-person phrasing merely to earn E-E-A-T points. Neutral,
well-sourced explainers are valid.

### Use These Patterns

| Pattern | Use Only When |
|---------|-------------|
| "When we tested..." | The test setup, sample, and result can be described |
| "In our experience..." | The relevant work and observation can be substantiated |
| "After implementing this for [client]..." | Case study context |
| "Over the past [N] years, I've found..." | Long-term observation |
| "Here's what our data shows..." | Introducing proprietary findings |
| "I've personally seen..." | Direct observation |
| "We ran this experiment across [N] sites..." | Multi-site testing |
| "What surprised us was..." | Counterintuitive findings |
| "The mistake most teams make is..." | Practitioner wisdom |
| "When I worked at [Company]..." | Named employer context |

### Signals to AVOID

| Anti-Pattern | Problem |
|-------------|---------|
| "As an expert in..." | Self-proclaimed authority, no evidence |
| "It is well known that..." | Vague consensus claim |
| "Studies show..." (no citation) | Unsourced authority claim |
| "Everyone agrees..." | Unfalsifiable |
| "Trust us when we say..." | Demands trust rather than earning it |
| Generic "top tips" language | Could have been written by anyone |
| Unsupported first-person claim | Performs experience without evidence |
| "In this article, we will..." | Filler, not experience signal |

---

## Trust Indicators

Trust is the most important member of the E-E-A-T family (December 2026 QRG).
Trust encompasses and validates all other signals.

### Site-Level Trust Signals

| Signal | Priority | Implementation |
|--------|----------|----------------|
| Contact page | Critical | Real email, phone, or contact form |
| About page | Critical | Company/author info, mission, team |
| Privacy policy | Critical | Required depending on jurisdiction, tracking, and data collection |
| Terms of service | High | Legal framework for content use |
| Editorial policy | High | How content is created, reviewed, updated |
| Physical address | High (local) | Required for LocalBusiness, helpful for all |
| Author social profiles | High | Verifiable external presence |
| HTTPS | Critical | Non-negotiable baseline |
| Clear ownership | High | Who publishes this site and why |

### Content-Level Trust Signals

| Signal | Implementation |
|--------|----------------|
| Source attribution | Every claim backed by named source |
| Transparent methodology | How data was collected, sample size |
| Conflict of interest disclosure | Affiliate links, sponsorships |
| Correction/update notes | "Updated [date]: corrected [what]" |
| Expert review | "Reviewed by [Expert Name], [credentials]" |
| Date transparency | Publish date AND last updated date visible |

**Trustworthiness requires source fidelity and claim-appropriate provenance.**
Experience and authority signals only land when the underlying claims are
verifiable. Include source identity, relevant dates, methodology, limitations,
stable URLs, and retrieval notes when those details are needed to identify or
interpret the evidence. No fixed citation form is required. See
`flow-alignment.md`.

---

## December 2026 QRG Key Principle

Google's Quality Rater Guidelines were revised on December 10, 2026 (189 pages,
checked 2026-12-15). The change log lists clearer guidance on query
interpretation and intent, rating guidance for multi-part queries, and Page
Quality guidance for outdated content and mildly misleading content. The
September 11, 2025 revision before it updated the YMYL definitions, including
"YMYL Government, Civics & Society."

The E-E-A-T framing is stable. The December 2026 revision still says:

> "Trust is the most important member of the E-E-A-T family because untrustworthy
> pages have low E-E-A-T no matter how Experienced, Expert, or Authoritative they
> may seem."

This means a page with brilliant expert content but missing trust signals (no
author attribution, no contact info, no source citations) will score low overall.
Trust is the foundation; the other three factors build on it.

---

## E-E-A-T Scoring Rubric

These are internal scoring weights for the claude-blog quality rubric. Google
does not publish numeric E-E-A-T weights.

| Factor | Internal Weight | Key Signals |
|--------|-----------------|-------------|
| Experience | 20% | First-hand knowledge, original content, case studies, personal testing, process documentation |
| Expertise | 25% | Credentials, technical depth, accuracy, comprehensiveness, professional background |
| Authoritativeness | 25% | Industry recognition, external citations, backlinks, reputation, speaking/publication history |
| Trustworthiness | 30% | Contact info, transparency, security, source attribution, editorial policy, corrections |

### Scoring Flow

Trust is evaluated FIRST. If trust is low, the overall E-E-A-T score is capped
regardless of how strong the other three signals are.

```
Trust Assessment → If Low → Cap at "Low E-E-A-T"
                 → If Adequate → Evaluate E + E + A → Combined Score
```

---

## E-E-A-T Framing by Topic Risk

Helpful, trustworthy content matters broadly, but evidence expectations scale
with topic risk and likely user harm. YMYL topics still carry the highest
scrutiny.

- **Highest risk**: health, finance, legal, safety, elections, civics, and other
  YMYL topics need strong credentials, sourcing, review, and harm-prevention
  language.
- **Medium risk**: technical, business, and product guidance needs evidence
  proportionate to the claim and potential harm. First-hand testing and a
  transparent methodology are required when the article claims a test or
  recommends a consequential action; neutral sourced analysis can rely on
  current, appropriate sources without inventing personal experience.
- **Lower risk**: hobby and entertainment topics still benefit from experience
  signals, but they do not need the same proof burden as health or finance.

### Practical Impact

A blog post about "best mechanical keyboards" should show first-hand testing and
transparent recommendations. A post about "best health insurance plans" needs a
much higher bar for credentials, review, sourcing, and legal or financial caveats.

---

## E-E-A-T Signals by Content Type

| Content Type | Experience | Expertise | Authoritativeness | Trustworthiness |
|-------------|------------|-----------|-------------------|-----------------|
| **Blog Post** | Author tested/used what they write about; personal anecdotes | Deep topic knowledge; technical accuracy | Links from other sites; author published elsewhere | Sourced claims; editorial policy; contact page |
| **Product Review** | Hands-on testing; original photos/video; owns the product | Technical specs knowledge; comparison framework | Known reviewer; multiple reviews published | Disclosure of affiliates; transparent scoring method |
| **How-To Guide** | Author has done the process; screenshots of their work | Step accuracy; edge cases covered; troubleshooting | Recognized practitioner; cited by others | Tested instructions; warnings included; updated dates |
| **News Article** | Reporter was present or interviewed sources directly | Subject matter knowledge; context provided | Established publication; editorial oversight | Multiple sources; corrections policy; byline |
| **Opinion/Editorial** | Author has relevant professional experience | Informed perspective backed by evidence | Published track record; industry standing | Clearly labeled as opinion; counterpoints acknowledged |

### Minimum Requirements by Content Type

| Content Type | Must Have |
|-------------|-----------|
| Blog Post | Named author, 2+ sourced stats, author bio with credentials |
| Product Review | Original photos, hands-on testing evidence, disclosure |
| How-To Guide | Author's own screenshots, tested steps, last-updated date |
| News Article | Named journalist, 2+ sources, publication editorial policy |
| Opinion/Editorial | Author credentials for topic, "Opinion" label, evidence |
