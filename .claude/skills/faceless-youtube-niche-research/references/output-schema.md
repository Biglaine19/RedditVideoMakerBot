# HTML report schema

The final deliverable is one self-contained `.html` file built from `assets/report-template.html`. Use plain language. Tables may be split when they become too wide. Do not omit a required field; use `unknown` with the reason.

## HTML contract

- Embed CSS and any small interaction code; require no build step or external framework.
- Keep all interface labels, explanations, warnings, and the disclaimer in clear English. Use short everyday words; explain any unavoidable YouTube or analytics term on first use. Keywords and channel names may remain in the researched language.
- Use the template's restrained YouTube-inspired red/ink palette and glass panels. Do not use YouTube trademarks or imply affiliation.
- Replace all `{{...}}` markers and sample rows. Escape untrusted source text before inserting it into HTML.
- Keep semantic landmarks, one `h1`, logical heading order, visible keyboard focus, meaningful link labels, and text labels alongside colors.
- Preserve comfortable line length and spacing. Put dense tables in horizontally scrollable regions with visible labels.
- Use responsive cards for the executive view and niche summaries. Do not overload the page with charts or decorative effects.
- Respect `prefers-reduced-motion`, maintain strong contrast, and provide a clean print style.
- Use direct clickable source links. Do not embed remote scripts, trackers, analytics, or third-party fonts.
- Keep the footer method credit linking to `https://github.com/notageek88/faceless-youtube-niche-research` in every generated report.
- Save with UTF-8 and set the correct document language.

## Research header

- Research date/time and timezone
- Language, region, and format
- Data windows: discovery 30d; Long outliers 60d; Shorts signal 90d
- Available and missing tools
- Policy check record and material changes
- Important limitations

## Executive view

Provide three sections with no forced item count:

1. `Best opportunities`
2. `Experimental`
3. `Avoid`

For every item, give the one-sentence thesis, strongest evidence, decisive risk, and confidence.

## Niche profile

Include all fields:

| Field | Required content |
|---|---|
| Niche | Clear niche label in the target language where useful |
| Classification | Best opportunities / Experimental / Avoid |
| Trend and type | rising/stable/declining/unclear + hype/evergreen/hybrid |
| Demand evidence | Recent YouTube and other direct signals |
| Competition | low/medium/high with observed drivers |
| Features | Audience promise, common formats, market-specific notes |
| Target audience | Who, need/state, language and geography |
| Search evidence | Characteristic keywords and absolute/relative evidence |
| Monetization evidence | Channel statuses and, if verifiable, cohort observed monetization speed; no time-to-YPP forecast |
| Typical video length | Observed range and sample/source |
| Underserved angles | Specific subniches with demand and competition evidence |
| Faceless suitability | strong/conditional/weak and viable original treatment |
| Production complexity | low/medium/high and operational drivers |
| Production economics | Sourced inputs, estimates with assumptions, or unknown |
| Content supply | Source availability, rights needs, and topic durability |
| New entrant signal | Young-channel evidence or unknown |
| Repeatability/outlier density | Definitions, sample, window, and result |
| Policy risk | low/medium/high, policy sections, safer execution or rejection reason |
| Confidence | high/medium/low with gaps |
| Sources | Direct links and access dates |

## Keyword evidence table

| Keyword | Language | Geography | Surface | Window | Monthly volume/range | Status | Trend index | Source/method |
|---|---|---|---|---|---:|---|---:|---|

Use `unknown` for absolute volume when only relative Google Trends data exists. Label opaque third-party numbers `estimate; methodology opaque`.

## Competitor table

### Long columns

Channel/link; relevance; first relevant upload/channel age basis; <=6 months; cadence and sample window; typical duration; recent view pattern; comment activity and sample; 60d outliers and definition; monetization status; evidence; limitations.

### Shorts columns

Channel/link; relevance; 90d Shorts views; 30M+ signal; cadence; sampled 1M+ frequency; repeated performance; monetization status; evidence; limitations.

Target 10–15 channels per niche. State the actual qualified count and never add weak matches to hit the target.

## Evidence gaps and next actions

List unknowns that could change the decision. If an absent integration would resolve them, offer to connect it and name the exact fields it would improve. Keep recommendations reversible and specific, such as validating one experimental angle with a small pilot.

## Required disclaimer

Include this meaning in the report's language:

> This research identifies evidence-backed signals, not guarantees. It does not promise views, virality, YPP acceptance, monetization timing, or income. Policies, demand, and competition change, and the content maker is responsible for originality, rights, compliance, production, and business decisions.
