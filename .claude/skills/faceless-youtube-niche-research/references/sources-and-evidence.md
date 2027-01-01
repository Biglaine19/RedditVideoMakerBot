# Sources and evidence rules

## Source order

Prefer sources in this order when they answer the same question:

1. official YouTube policy pages and first-party channel/video pages;
2. first-party platform trend surfaces and official APIs;
3. connected analytics products with disclosed methodology, such as vidIQ, NexLev, Google Ads Keyword Planner, or comparable services;
4. reproducible calculations from visible public data;
5. reputable secondary reporting for context only.

Search snippets, screenshots without provenance, generic niche lists, and other creators' claims are discovery leads, not sufficient evidence by themselves.

## Availability audit

Before collecting data, list available and missing capabilities. Check for:

- public web/browser access;
- YouTube channel/video data and upload dates;
- Google Trends, including YouTube Search where available;
- an absolute keyword-volume source;
- TikTok and Instagram public trend evidence;
- vidIQ, NexLev, or comparable channel analytics.

When a useful tool is absent, say what is missing and offer a connection in plain language, for example: “vidIQ or NexLev is not connected. Connecting one could improve channel-age, outlier, and keyword estimates. I can continue with public evidence, but those fields may remain unknown.” Never invent installation steps or claim a connection succeeded.

## Evidence ledger

For every non-trivial number or classification, retain:

- source name and direct URL where possible;
- date/time observed;
- metric window and units;
- target platform, geography, and language;
- whether it is `observed`, `source estimate`, or `calculated estimate`;
- calculation for derived values;
- limitation or missing field.

Use exact counts only when the source exposes them. Preserve displayed rounding such as `1.2M`; do not manufacture extra precision.

## Search volume

Create a keyword set that represents each niche: core term, audience-language synonyms, topic entities, problem/intent phrases, and several underserved-angle terms.

For each keyword report:

- keyword and language;
- geography;
- search surface (`Google Web`, `YouTube Search`, or another named surface);
- time window;
- monthly volume or range;
- status: `observed`, `estimate`, or `unknown`;
- source and methodology note.

Rules:

- Google Trends is normalized relative interest, usually 0–100, not absolute volume. Report it separately as `trend index`.
- A third-party volume may be reported as `estimate` only with the product name, geography, date, and available methodology. If methodology is opaque, explicitly say `estimate; methodology opaque`.
- If only Google Trends or autocomplete is available, set absolute volume to `unknown`; report the relative trend or query evidence separately.
- Do not combine Web Search and YouTube Search volume as if they were the same metric.
- Do not extrapolate a global total from one country without a documented model and explicit estimate label.

## Monetization status taxonomy

Use one label only:

- `confirmed`: current, direct, verifiable evidence that the channel is in YPP or monetized, such as an explicit creator disclosure corroborated by a channel monetization feature. Cite it.
- `strong evidence`: multiple current platform-visible monetization features or equally strong independent evidence, but no direct confirmation. Name the signals.
- `likely eligible`: visible public metrics appear to meet a currently verified YPP route; acceptance and policy review remain unknown. State which route and missing data.
- `unknown`: evidence is insufficient, ambiguous, unavailable, or depends on private analytics.
- `not eligible`: current public evidence proves the channel does not meet any applicable entry route, or a reliable current source confirms ineligibility. State the narrow basis and date. Do not infer policy rejection.

Ads appearing on content are never proof that the creator receives revenue. A threshold is eligibility evidence, not proof of acceptance.

## Confidence

Assign `high`, `medium`, or `low` based on evidence coverage, source quality, recency, and agreement across sources. Explain the missing evidence that prevents a higher rating. Confidence measures the analysis, not the probability of success.
