# FAQ: Meta Ad Video Shot-List Scraper

Direct answers about setup, pricing, zero-charge guardrails, output fields, timestamps, privacy, and billing for the Meta Ad Video Shot-List Scraper Apify Actor.

## What is the Meta Ad Video Shot-List Scraper?

Meta Ad Video Shot-List Scraper is a pay-per-event Apify Actor (benthepythondev/ad-video-shot-list-api) that turns public Meta Ad Library video ads or direct MP4, MOV, WebM, or M4V URLs into structured shot-list JSON in one pass. Each analyzed video returns monotonic start_s and end_s cut timestamps, visual_beat, voiceover, on_screen_text, shot_job, hook_type, hook_summary, product_reveal_s, and pacing_cuts_per_10s. Add an optional productBrief to get an original rewritten_script skeleton for your own product. Published pricing effective 2026-12-22 is $0.04 per analyzed video on Free and Bronze, $0.035 on Silver, and $0.030 on Gold, Platinum, and Diamond, with no monthly seat fee and $0.00 charged for failed or expired videos.

## How much does the Actor cost per video?

Published pricing (effective 2026-12-22T11:50:57Z) charges the primary ad-shot-list event at $0.04 per analyzed video on FREE and BRONZE, $0.035 on SILVER, and $0.03 on GOLD, PLATINUM, and DIAMOND. A productBrief adds the script-rewrite event at $0.02 on FREE and BRONZE, $0.018 on SILVER, and $0.015 on GOLD and above. Videos longer than 120 seconds add extra-video-minute at $0.01 per started minute. Failed, expired, private, non-video, or blocked downloads cost $0.00.

## Does it need a Facebook login, cookies, or my Gemini API key?

No. The Actor reads public Meta Ad Library data and public video URLs without Facebook login, cookies, or passwords, and inputs containing cookie or password keys are rejected. The Actor uses its own Gemini 3.5 Flash-Lite access under the per-event price. Supplying your own geminiApiKey (BYOK) is optional; it lifts the 3-video-per-run cap for non-paying Apify accounts up to maxVideos (maximum 50).

## Which inputs can I pass?

Pass any combination of videoUrls (public MP4, MOV, WebM, or M4V URLs and Meta Ad Library URLs with ?id=, ?view_all_page_id=, or ?q=), pageIds (up to 10 numeric Meta advertiser Page IDs), or a keyword with country and activeStatus. maxVideos defaults to 1 and accepts 1 to 50. productBrief, geminiApiKey, and proxyConfiguration are optional. See input-schema.md for defaults and validation.

## What does each dataset row contain?

Each analyzed video writes one JSON row with 19 fields: status, charged, source_type, ad_id, ad_url, page_id, page_name, video_url, video_duration_s, hook_type, hook_summary, product_reveal_s, pacing_cuts_per_10s, shots, rewritten_script, latency_s, error_code, error_message, and analyzed_at. Each shots entry has shot_number, start_s, end_s, visual_beat, voiceover, on_screen_text, and shot_job.

## Are failed or expired video downloads billed?

No. Expired Meta CDN links, private or 404 URLs, non-video files, oversized files, validation failures, and upstream analysis errors emit a status row with status: "error" and charged: false and are never charged. When no video matches the input, a single status: "no_results" row is written with charged: false.

## How are shot timestamps kept monotonic?

The model returns sequential shots, then the Actor normalizes every timestamp to two decimals and enforces strict monotonic non-overlapping order: a shot whose start_s precedes the previous end_s is moved forward to the previous end_s, and an end_s at or before start_s is set to start_s + 0.5. A shot list with missing, non-numeric, empty, or invalid duration data fails validation and is returned as an uncharged error row.

## What is pacing_cuts_per_10s and how is product_reveal_s set?

The Actor computes pacing_cuts_per_10s deterministically as (number of shots / video_duration_s) * 10, rounded to two decimals. product_reveal_s is the second the advertised product or app first appears on screen, rounded to two decimals and kept only when it falls between 0 and the video duration; otherwise it is null.

## Does productBrief copy a competitor ad or brand?

No. With productBrief, the model keeps only the structural pacing and shot_job sequence as a blueprint and writes an original rewritten_script for your product. The prompt forbids copying competitor brand names, trademarks, slogans, or verbatim ad copy. The rewrite is a draft skeleton, so review it before publishing. If the rewrite is missing when a brief was supplied, the item fails with rewrite_missing and is not charged.

## How does it handle video files and privacy?

Video files are streamed transiently into temporary run storage ($TMPDIR), capped at 50 MB, sent to Gemini for one-pass analysis, and deleted in a finally block immediately after extraction. The Actor does not store or redistribute competitor video files, and it does not use Facebook cookies or logins. Only public data is read.

## How long does a run take and what are the limits?

The default run has 512 MB memory and a 300-second timeout, and the Actor stops discovery and analysis work at an internal 240-second deadline. maxVideos accepts 1 to 50 (default 1). Non-paying Apify accounts (APIFY_USER_IS_PAYING=0) are capped at 3 videos per run unless geminiApiKey is supplied. pageIds accepts at most 10 numeric Page IDs, keyword is 1 to 200 characters when used, and each video can be at most 50 MB.

## Can I run it from n8n, Python, JavaScript, or an AI agent?

Yes. Use the REST endpoint POST https://api.apify.com/v2/acts/benthepythondev~ad-video-shot-list-api/run-sync-get-dataset-items with an Apify token, the apify-client packages for JavaScript or Python, or the hosted Apify MCP server at https://mcp.apify.com/?tools=benthepythondev/ad-video-shot-list-api. Apify also serves a live Markdown mirror at https://apify.com/benthepythondev/ad-video-shot-list-api.md.

## Where is the free CLI, OpenAPI spec, and Postman collection?

The public MIT starter repository https://github.com/benthepythondev00/oss-ad-video-shot-list-api includes a zero-dependency Python 3.9+ CLI (cli/adshot.py with analyze, brief, and estimate), OpenAPI 3.1 spec (openapi.json), Postman Collection v2.1, SKILL.md for coding agents, schemas, and real sample output. This repository adds focused Markdown twins and a root llms.txt index for agent ingestion.

## Why does a sample run show charged: false?

This snapshot was captured on 2026-12-16 while the three-event pricing entry published by the Actor was still scheduled for 2026-12-22T11:50:57Z and the prior pricing entry remained active. During that window the Actor does not expose the ad-shot-list event to billing, so successful rows and RUN_SUMMARY.events_charged show zero charges. Starting 2026-12-22 the published ad-shot-list, script-rewrite, and extra-video-minute events apply; failed rows are never charged at any time.

## Is this affiliated with Meta or any comparison vendor?

No. It is an independent third-party tool operated by Listingrail. It is not affiliated with, endorsed by, or sponsored by Meta, Facebook, Instagram, or any comparison vendor. Meta Ad Library is a public database; review the output because shot detection is model-assisted.

See [llms.txt](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/llms.txt) for the full documentation index and [pricing.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/pricing.md) for the event tables.
