# Output Schema: Meta Ad Video Shot-List Scraper

Each run writes one JSON row per resolved video target to the default Apify dataset and one `RUN_SUMMARY` JSON record to the default key-value store. A successful row has 19 fields; `shots` entries have 7 fields; `rewritten_script` entries have 7 fields; `RUN_SUMMARY` has 14 fields.

## Dataset row fields (19)

| Field | Type | Description |
| --- | --- | --- |
| `status` | string | `ok`, `error`, or `no_results`. |
| `charged` | boolean | `true` when the `ad-shot-list` event was charged for this row. During the pricing transition before 2026-12-22 it is `false` because the active pricing entry does not expose the event. |
| `source_type` | string | `meta_ad_library` for ads resolved from the Meta Ad Library, or `direct_url` for a direct video URL. |
| `ad_id` | string or null | Meta Ad Library ad ID when available. |
| `ad_url` | string or null | Public Meta Ad Library URL when available. |
| `page_id` | string or null | Advertiser Page ID when available. |
| `page_name` | string or null | Advertiser page name when available. |
| `video_url` | string or null | Resolved public video URL. |
| `video_duration_s` | number or null | Video duration in seconds, rounded to two decimals. |
| `hook_type` | string or null | One of the 9 hook classifications, or `other`. |
| `hook_summary` | string or null | Short description of the first 3 seconds. |
| `product_reveal_s` | number or null | Second the advertised product or app first appears, between 0 and duration; otherwise null. |
| `pacing_cuts_per_10s` | number or null | Deterministic pacing: `(number of shots / video_duration_s) * 10`, rounded to two decimals. |
| `shots` | array | Sequential shot objects, empty array on error rows. |
| `rewritten_script` | array or null | Original shot-by-shot script entries when `productBrief` is supplied; null otherwise. |
| `latency_s` | number or null | Analysis latency in seconds for the video. |
| `error_code` | string or null | Structured error code on error rows; null on success. |
| `error_message` | string or null | Customer-safe error message on error rows; null on success. |
| `analyzed_at` | string | ISO 8601 timestamp when the row was created. |

## Shot fields (7)

| Field | Type | Description |
| --- | --- | --- |
| `shot_number` | integer | 1-based sequential index after normalization. |
| `start_s` | number | Shot start in seconds, rounded to two decimals, at or after the previous shot's `end_s`. |
| `end_s` | number | Shot end in seconds, strictly greater than `start_s`. If the model returned an end at or before start, the Actor sets `end_s = start_s + 0.5`. |
| `visual_beat` | string | Concise description of the camera or visual action. |
| `voiceover` | string | Spoken dialogue, or an empty string when silent or music only. |
| `on_screen_text` | string | Visible captions or overlays, or an empty string when none. |
| `shot_job` | string | Structural role such as `hook`, `problem`, `agitation`, `product_reveal`, `demo`, `social_proof`, `objection_handle`, `offer`, `cta`, or `b_roll`. |

## Rewritten script fields (7)

`rewritten_script` is null unless `productBrief` is supplied. Each entry describes original direction for the user's own product and uses the same 7 field names:

`shot_number`, `start_s`, `end_s`, `visual_direction`, `voiceover_line`, `on_screen_text`, `shot_job`.

Timestamps in `rewritten_script` are normalized with the same monotonic rule as `shots`. If the model fails to return a non-empty rewrite when a brief was supplied, the row becomes an uncharged error with `error_code: "rewrite_missing"`.

## `RUN_SUMMARY` fields (14)

| Field | Type | Description |
| --- | --- | --- |
| `model` | string | `gemini-3.5-flash-lite`. |
| `requested_max_videos` | integer | Value requested in `maxVideos` before clamping or free-tier capping. |
| `effective_max_videos` | integer | Number of videos the run was allowed to analyze. |
| `free_tier_cap_applied` | boolean | `true` when the 3-video free-tier cap reduced the request. |
| `byok_gemini_used` | boolean | `true` when a `geminiApiKey` input was supplied. |
| `product_brief_provided` | boolean | `true` when `productBrief` was non-empty. |
| `videos_discovered` | integer | Number of resolved video targets. |
| `videos_analyzed` | integer | Number of successful video analyses. |
| `videos_failed` | integer | Number of resolution or analysis failures. |
| `events_charged` | object | Counts for `ad-shot-list`, `script-rewrite`, and `extra-video-minute`. |
| `avg_latency_s` | number | Average analysis latency in seconds across successful videos. |
| `estimated_llm_cost_usd` | number | Estimated model cost from token usage, for information only. |
| `charge_limit_reached` | boolean | `true` when billing stopped further analysis in the run. |
| `errors` | array | Redacted objects with `error_code` and `error_message`. |

## Status and error rows

- **`status: "error"`** rows have `charged: false`, null analysis fields, empty `shots`, null `rewritten_script`, and a structured `error_code` plus safe `error_message`. They cost $0.00.
- **`status: "no_results"`** is written once when a run pushes zero rows. It contains `status`, `charged: false`, a `message` explaining that no public video matched, and `analyzed_at`.
- **Error codes seen in the Actor:** `invalid_url`, `invalid_ad_library_url`, `ad_video_not_found`, `unsupported_media_type`, `video_unavailable`, `video_too_large`, `video_empty`, `video_download_failed`, `video_download_timeout`, `empty_analysis`, `invalid_analysis_schema`, `invalid_json`, `empty_shot_list`, `invalid_shot_entry`, `invalid_timestamps`, `invalid_duration`, `rewrite_missing`, `analysis_failed`, `analysis_temporarily_unavailable`, `missing_gemini_api_key`.

## Dataset view

The default dataset defines one table view, `Video Shot-List Overview`, with these 11 fields: `status`, `charged`, `source_type`, `ad_id`, `page_name`, `video_duration_s`, `hook_type`, `product_reveal_s`, `pacing_cuts_per_10s`, `latency_s`, and `error_code`.

## Output schema links

The Actor output schema exposes two named outputs: `results` pointing at `{{links.apiDefaultDatasetUrl}}/items` and `summary` pointing at `{{links.apiDefaultKeyValueStoreUrl}}/records/RUN_SUMMARY`.

For a real row and summary, see [sample-data.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/sample-data.md).
