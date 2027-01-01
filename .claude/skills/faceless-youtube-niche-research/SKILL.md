---
name: faceless-youtube-niche-research
description: Research and compare current faceless YouTube niche opportunities for a specified language, market, and Long or Shorts format using recent, source-backed demand, competition, monetization, and policy evidence.
---

# Faceless YouTube Niche Research

Find defensible faceless YouTube opportunities without inventing demand, revenue, monetization, or growth claims.

## Required inputs

Establish these before research:

- target language;
- format: `Long` or `Shorts`;
- target country/region, or explicitly `Global`;
- optional interests, exclusions, production limits, and budget.

Ask only for missing inputs that materially change the result. State any safe default used. Treat “current month” as the rolling 30 days ending on the research date. The competitor outlier window is 60 days; the Shorts commercial-signal window is 90 days.

## Workflow

1. **Run the policy gate first.** Read [references/policy-gate.md](references/policy-gate.md), open the official YouTube sources during this run, record the access date, and screen proposed niches before ranking them. Never rely only on remembered policy thresholds or labels.
2. **Audit available evidence sources.** Read [references/sources-and-evidence.md](references/sources-and-evidence.md). Check which public browsing, YouTube, Google Trends/Search, keyword, TikTok, Instagram, vidIQ, NexLev, or comparable tools are actually available. If a useful integration is absent, explicitly offer to connect it and explain what evidence it would add. Do not claim it is installed or block all research when public sources can still support a narrower result.
3. **Discover, then validate.** Read [references/research-method.md](references/research-method.md). Use YouTube as the primary validation surface. Treat TikTok and Instagram as early cross-platform signals, not proof that a niche works on YouTube.
4. **Build an evidence ledger.** Attach a source, observation date, window, geography, language, and method to every material metric. Use `unknown` when evidence is unavailable. Use `estimate` only when the source provides an estimate or the calculation is reproducible; show the method and source.
5. **Classify only supported opportunities.** Do not force a fixed number of niches. Put each validated candidate in `Best opportunities`, `Experimental`, or `Avoid`; explain the classification and confidence.
6. **Deliver a standalone HTML report.** Read [references/output-schema.md](references/output-schema.md), copy [assets/report-template.html](assets/report-template.html), and replace its sample content with the research. The final user-facing result must be a self-contained `.html` file, not only chat text or Markdown. Write the interface and explanations in clear English without unexplained professional terms; keep target-language keywords and channel names as found. Distinguish facts from interpretations and make gaps visible.

## Non-negotiable rules

- Do not fabricate metrics, channel ages, upload cadence, comments, outliers, search volume, monetization status, production cost, or policy conclusions.
- Never describe Google Trends 0–100 interest as absolute search volume.
- Do not infer monetization merely from ads appearing on a video.
- Use only these channel monetization labels: `confirmed`, `strong evidence`, `likely eligible`, `unknown`, `not eligible`. Apply the definitions in the evidence reference.
- For Long, seek 10–15 competitors per niche, preferring channels no older than six months that publish regularly, have genuine comment activity, and show recent outliers in the last 60 days. If fewer qualify, return fewer and disclose the shortfall; never pad the list.
- For Shorts, treat 30M+ views in 90 days, regular publishing, and repeated 1M+ videos as strong commercial signals only. They never guarantee YPP acceptance or monetization.
- Penalize or place in `Avoid` niches dependent on reused, mass-produced, repetitive, misleading, copyright-risky, unsafe, or advertiser-unfriendly execution. Faceless or AI-assisted production is not automatically disallowed; judge originality, viewer value, disclosure duties, and execution risk.
- Do not promise that a niche or video will “go viral,” reach YPP, or earn a particular amount. The content maker owns execution and risk.
- Prefer a smaller defensible report over a larger speculative one.

## Completion check

Before delivering, confirm that policy pages were checked during this run; all requested fields and keyword evidence are present or marked `unknown`; competitor tables follow the selected format; every important claim is traceable; risky niches are excluded from `Best opportunities`; the disclaimer and method credit remain in the footer; and the standalone HTML opens without external build steps, remains readable on mobile, and contains no unreplaced template markers.
