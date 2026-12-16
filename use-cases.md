# Use Cases: Meta Ad Video Shot-List Scraper

The Actor returns structured shot lists, not raw transcripts. That makes it useful anywhere a team compares creative structure, builds a brief from a winning ad, or routes creative data into another tool. Each workflow below names the input to pass and the output fields to use.

## 1. Creative teardown before writing a new ad

A performance creative team finds a competitor video ad in the Meta Ad Library and wants to understand why it works before producing a new spot.

1. Copy the Meta Ad Library URL with `?id=<ad_id>` into `videoUrls`.
2. Run with `maxVideos: 1`.
3. Read `hook_type` and `hook_summary` for the opening angle.
4. Read each shot's `visual_beat`, `voiceover`, `on_screen_text`, and `shot_job` to map the structure.
5. Compare `product_reveal_s` and `pacing_cuts_per_10s` with your own ads.

Use the result as a structural reference. Do not copy the competitor's brand names, on-screen text, or voiceover lines into your ad.

## 2. Build an original script skeleton for your product

A brand has a winning ad structure but needs copy for its own offer.

1. Pass the winning ad URL in `videoUrls`.
2. Add a `productBrief` with product, buyer, proof points, and offer.
3. Run with `maxVideos: 1` and set `maxTotalChargeUsd=0.06005` on the run URL for one video with a rewrite.
4. Read `rewritten_script` for original `visual_direction`, `voiceover_line`, and `on_screen_text` entries.
5. Hand the entries to a writer or editor for review.

The rewrite keeps the pacing and `shot_job` blueprint but is prompt-constrained not to reuse competitor names, trademarks, slogans, or verbatim ad copy. It is a draft, not a finished script.

## 3. Batch hook and pacing analysis for a category

An agency tracks how competing brands open their video ads across a category.

1. Pass up to 10 advertiser Page IDs in `pageIds`, or use a `keyword` with `country` and `activeStatus`.
2. Set `maxVideos` to a manageable batch, such as 10 to 25, and set `maxTotalChargeUsd` on the run URL.
3. Read `hook_type` distribution, `product_reveal_s`, and `pacing_cuts_per_10s` per advertiser.
4. Export the `shots` array to a table for a hook and pacing comparison.

Start with one video to verify the Page ID or keyword resolves in the right country, then run the batch.

## 4. n8n or Make creative watch

An automation builder wants new Meta Ad Library video ads summarized into a sheet or Slack channel.

1. Trigger an n8n HTTP Request node on a schedule.
2. Call `POST https://api.apify.com/v2/acts/benthepythondev~ad-video-shot-list-api/run-sync-get-dataset-items` with an Apify token, `maxVideos: 1`, and your `keyword` or `pageIds`.
3. Filter rows where `status` equals `ok`.
4. Map `page_name`, `ad_url`, `hook_type`, `product_reveal_s`, `pacing_cuts_per_10s`, and `shots` into Google Sheets, Notion, or Slack.
5. Route rows where `status` equals `error` to a low-priority log with `error_code`; those rows are uncharged.

If a run returns `status: "no_results"`, treat it as an empty result and avoid alerting as if the Actor failed.

## 5. AI agent creative research

An AI agent or MCP client can fetch a shot list on demand without brittle HTML scraping.

1. Enable the Actor in the Apify MCP server: `https://mcp.apify.com/?tools=actors,docs,benthepythondev/ad-video-shot-list-api,apify/web-fetch,apify/web-search`.
2. Ask the agent to analyze a specific Meta Ad Library URL or search keyword.
3. The agent can read `hook_type`, `shots`, and `runtime summary` from the dataset.
4. For repeatable pipelines, the agent can call the REST endpoint or the OSS starter CLI (`cli/adshot.py`) in a sandbox.

Offer the user a cost estimate first: `$0.04` per analyzed video on Free or Bronze, `$0.035` on Silver, `$0.03` on Gold and above, plus `$0.02`/`$0.018`/`$0.015` when a rewrite is requested.

## 6. Compare many ads against one internal brief

A growth team has 20 competitor video ads and wants to see which structures fit its own product story.

1. Pass the 20 Meta Ad Library URLs in `videoUrls` and a shared `productBrief`.
2. Set `maxVideos: 20` (or smaller batches on a non-paying account, which is capped at 3 videos per run without a BYOK key).
3. Compare the original `shots` structure with the returned `rewritten_script` for each ad.
4. Pick the structures whose `shot_job` sequence and pacing fit the product, then pass those drafts to a human writer.

Set `maxTotalChargeUsd` before the batch. A 20-video run with briefs costs about `$1.20` on Free or Bronze, `$1.06` on Silver, and `$0.90` on Gold, before the small run start buffer.

## Fields to route to your tools

- **Dashboards:** `hook_type`, `product_reveal_s`, `pacing_cuts_per_10s`, `video_duration_s`, `latency_s`.
- **Creative briefs:** `hook_summary`, `shots[].visual_beat`, `shots[].voiceover`, `shots[].on_screen_text`, `shots[].shot_job`.
- **Script drafts:** `rewritten_script[].visual_direction`, `rewritten_script[].voiceover_line`, `rewritten_script[].on_screen_text`.
- **Error logs:** `status`, `charged`, `error_code`, `error_message`, `RUN_SUMMARY.errors`.

See [api-and-mcp.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/api-and-mcp.md) for endpoints and [sample-data.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/sample-data.md) for real rows.
