# Meta Ad Video Shot-List Scraper: Overview

The Meta Ad Video Shot-List Scraper is a pay-per-event Apify Store Actor (`benthepythondev/ad-video-shot-list-api`) that analyzes public Meta Ad Library video ads and direct MP4, MOV, WebM, or M4V URLs in one pass. Each analyzed video returns a structured shot list with strictly monotonic `start_s` and `end_s` cut timestamps, `visual_beat`, `voiceover`, `on_screen_text`, and `shot_job` for every shot, plus ad-level `hook_type`, `hook_summary`, `product_reveal_s`, and `pacing_cuts_per_10s`. Add an optional `productBrief` to receive an original shot-by-shot `rewritten_script` skeleton for your own product.

- **Live Actor and checkout:** https://apify.com/benthepythondev/ad-video-shot-list-api
- **Actor ID:** `r6TUxUU4amYjg62aC`
- **Publisher:** `benthepythondev` on Apify
- **Operator:** Listingrail (https://listingrail.com/)
- **Snapshot:** 2026-12-16, Actor build 1.0.7
- **Free MIT starter kit:** https://github.com/benthepythondev00/oss-ad-video-shot-list-api

## Who is it for?

- Performance creative teams that need a shot-by-shot teardown of winning video ads before writing a new brief.
- DTC brands and app marketers comparing hooks, pacing, and product reveal timing against their own scripts.
- Creative agencies and UGC studios that want repeatable shot-list JSON at pay-per-video prices instead of monthly spy-tool seats.
- n8n, Make, and AI agent builders that need structured creative data to route into Sheets, Notion, a CRM, or a reporting pipeline.

## What each run returns

Every run writes one dataset row per resolved video target plus a `RUN_SUMMARY` record in the key-value store:

1. **Successful row (`status: "ok"`)** with 19 fields: `status`, `charged`, `source_type`, `ad_id`, `ad_url`, `page_id`, `page_name`, `video_url`, `video_duration_s`, `hook_type`, `hook_summary`, `product_reveal_s`, `pacing_cuts_per_10s`, `shots`, `rewritten_script`, `latency_s`, `error_code`, `error_message`, and `analyzed_at`.
2. **Shot entries** with 7 fields each: `shot_number`, `start_s`, `end_s`, `visual_beat`, `voiceover`, `on_screen_text`, and `shot_job`.
3. **Rewritten script entries** (only with `productBrief`) with `shot_number`, `start_s`, `end_s`, `visual_direction`, `voiceover_line`, `on_screen_text`, and `shot_job`.
4. **Uncharged error row (`status: "error"`)** with `charged: false`, a structured `error_code`, and a customer-safe `error_message`. Failed, expired, private, non-video, or oversized downloads cost $0.00.
5. **Empty-run row (`status: "no_results"`)** with `charged: false` when no public video matches the input.

## How the pipeline works

1. **Resolve inputs.** The Actor accepts public Meta Ad Library URLs (`?id=...`, `?view_all_page_id=...`, `?q=...`), up to 10 numeric advertiser Page IDs, a keyword search, or direct public video URLs. It reads public Meta Ad Library GraphQL data without Facebook login or cookies and deduplicates targets by ad ID or video URL.
2. **Stream transient media.** Public videos are validated against SSRF rules, streamed into temporary run storage (`$TMPDIR`) with a 50 MB cap and 25-second download timeout, and deleted in a `finally` block right after extraction.
3. **Extract shot lists.** Gemini 3.5 Flash-Lite (`gemini-3.5-flash-lite`) returns structured JSON for the shot list, hook classification, product reveal second, and optional original script rewrite.
4. **Normalize and validate.** Timestamps are rounded to two decimals and enforced to be strictly monotonic and non-overlapping. `pacing_cuts_per_10s` is computed deterministically from shot count and duration. Invalid output becomes an uncharged error row.
5. **Bill and report.** Only successfully analyzed videos are billed. The `RUN_SUMMARY` record reports discovered, analyzed, and failed counts, events charged, average latency, estimated model cost, and redacted errors.

## Live state at snapshot

- 169 total runs, 1 total user, 0 reviews, 0 bookmarks.
- 30-day public run stats: 29 succeeded, 0 failed, 0 aborted, 0 timed out.
- Latest build 1.0.7 finished 2026-12-16T13:51:46.835Z; last run started 2026-12-16T13:51:49.992Z.
- Categories: Marketing, AI, Social media. Default run: 512 MB memory, 300-second timeout.
- Real sample run `paJLH2e35wccYZy4P` (2026-12-16): one analyzed video, 15 monotonic shots, 22.25 seconds, `hook_type: "visual_demo"`, `product_reveal_s: 20.25`, `pacing_cuts_per_10s: 6.74`.

## Pricing summary

- **Published pricing effective 2026-12-22T11:50:57Z:** `ad-shot-list` $0.04 per analyzed video on Free and Bronze ($0.035 Silver, $0.03 Gold, Platinum, and Diamond); `script-rewrite` adds $0.02 ($0.018 Silver, $0.015 Gold+) when `productBrief` returns a rewrite; `extra-video-minute` adds $0.01 per started minute over 120 seconds. No monthly seat fee.
- **Pricing active on 2026-12-16:** a legacy pricing entry from the prior actor in the same Apify slot (started 2026-12-07), so the Store header shows "from $2.00 / 1,000 listings" and successful runs show `charged: false` until the published entry starts. The detailed states are documented in pricing.md.
- **Free events:** failed, expired, private, non-video, oversized, or blocked downloads; validation failures; upstream analysis errors; empty runs; and `status: "error"` or `status: "no_results"` rows.

See [pricing.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/pricing.md) for the full event tables and cost math.

## Related documentation

- [Pricing](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/pricing.md)
- [Quickstart](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/quickstart.md)
- [Input Schema](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/input-schema.md)
- [Output Schema](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/output-schema.md)
- [Hook Types and Shot Jobs](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/hook-types.md)
- [Pipeline and Sources](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/pipeline-and-sources.md)
- [API and MCP](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/api-and-mcp.md)
- [Sample Data](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/sample-data.md)
- [Comparison](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/comparison.md)
- [Use Cases](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/use-cases.md)
- [FAQ](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/faq.md)
- [Data Use and Privacy](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/data-use-and-privacy.md)
- [Live Actor page](https://apify.com/benthepythondev/ad-video-shot-list-api)
- [Live Apify Markdown mirror](https://apify.com/benthepythondev/ad-video-shot-list-api.md)
