# Comparison: Meta Ad Video Shot-List Scraper

The Meta Ad Video Shot-List Scraper is built for one job: turn a public Meta Ad Library video ad or direct video URL into a structured shot list with monotonic cut timestamps, hook type, product reveal second, pacing, and an optional original script rewrite. The comparison below uses rival details recorded in the Actor's listing research on 2026-12-08. Check each vendor's live page for current prices and features before buying.

## Capability comparison

| Capability | Meta Ad Video Shot-List Scraper | `tubetext/video-breakdown-ai` | `steadyfetch/facebook-ads-transcript-scraper` | Foreplay (SaaS) |
| --- | --- | --- | --- | --- |
| Native Meta Ad Library URL, Page ID, or keyword ingestion | Yes, one pass, no login | No, requires chaining a second Actor | Yes | UI and Chrome extension |
| Direct MP4, MOV, WebM, M4V URLs | Yes | Yes | No | Not applicable |
| Structured shot list with monotonic `start_s` and `end_s` | Yes | Yes | No, transcript only | Manual briefs |
| `visual_beat`, `voiceover`, `on_screen_text`, `shot_job` per shot | Yes | Partial | Transcript only | Manual |
| `hook_type`, `product_reveal_s`, `pacing_cuts_per_10s` | Yes | Partial | No | No |
| Optional `productBrief` original `rewritten_script` | Yes, additive `script-rewrite` event | No | No | In-app only |
| Residential proxy MB surcharge | `$0.00` | Recorded `$0.015/MB` | `$0.00` | Not applicable |
| Failed or expired download fee | `$0.00` | Recorded `$0.005/attempt` | `$0.00` | Not applicable |
| Pricing model | Pay per analyzed video, `$0` monthly seat fee | Per video plus surcharges | Per ad plus row fee | Monthly seat plans |

## Rival links and notes recorded 2026-12-08

- [tubetext/video-breakdown-ai](https://apify.com/tubetext/video-breakdown-ai): listed at `$0.030` Free / `$0.022` Gold per video plus `$0.01` per extra minute, `$0.015/MB` residential proxy, and `$0.005` failed-download fee; 212 monthly users, 455 total users, 1,141 runs in 30 days at the time. It covers TikTok, Instagram, and YouTube hook and shot-list analysis but needs a separate scraper for Meta Ad Library ingestion.
- [steadyfetch/facebook-ads-transcript-scraper](https://apify.com/steadyfetch/facebook-ads-transcript-scraper): listed at `$0.030` Free / `$0.020` Gold per transcript plus `$0.004` per ad row and a `$0.005` long-video surcharge; 74 monthly users, 293 total users, 322 runs in 30 days at the time. It searches the Meta Ad Library and returns transcripts with zero-charge guardrails, but no visual shot list, cut timestamps, `product_reveal_s`, or script rewrite.
- [apimy/video-breakdown-ai](https://apify.com/apimy/video-breakdown-ai): listed at `$0.022` Free / `$0.019` Gold per video plus `$0.012` per extra minute, `$0.003/MB` residential proxy, and a `$0.004` backup source fee; 39 monthly users, 58 total users, 186 runs in 30 days at the time. It returns shot lists, pacing, transcript, on-screen text, and a fill-in-the-blank template for social or MP4 URLs, but lacks native Meta Ad Library search and Page ID ingestion and custom product-brief rewrites.
- [Foreplay](https://www.foreplay.co/pricing): creative swipe-file and briefing SaaS with recorded plans from `$59` per month Basic (one user, additional seats) to `$459` per month Agency. It uses a Chrome extension and team boards rather than pay-per-event API calls.

## Where this Actor fits

- **When you already have ad URLs, Page IDs, or a keyword:** one pass from public Meta Ad Library search to shot-list JSON removes the second Actor and the failure-prone URL handoff.
- **When you need consistent machine-readable shots:** monotonic timestamps, deterministic pacing, and a fixed hook list make output easy to compare across ads and brands.
- **When you need an original script skeleton:** the `productBrief` path adds an original shot-by-shot direction draft for your own product instead of copying the competitor's copy.
- **When volume is low or spiky:** pay-per-video pricing with no monthly seat fee avoids a subscription when you analyze a handful of ads a week.

## Limits and tradeoffs to know

- Shot detection is model-assisted. Review `visual_beat`, `voiceover`, and `on_screen_text` before using them in a client deliverable.
- The Actor analyzes video files up to 50 MB only. Larger or private videos fail without charge.
- It does not measure spend, impressions, reach, clicks, conversions, or audience targeting. Use a Meta ad library metadata scraper for those fields.
- Non-paying Apify accounts are capped at 3 videos per run unless a BYOK `geminiApiKey` is supplied.
- The live pricing entry on 2026-12-16 is still the legacy entry from the prior Actor in the slot; the published three-event pricing starts 2026-12-22. See [pricing.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/pricing.md).

## Related docs

- [Overview](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/overview.md)
- [Use Cases](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/use-cases.md)
- [FAQ](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/faq.md)
- [Live Actor](https://apify.com/benthepythondev/ad-video-shot-list-api)
