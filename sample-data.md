# Sample Data: Meta Ad Video Shot-List Scraper

This page shows two real rows captured from public Apify Actor runs on 2026-12-16 and stores the full rows in `data/sample-run.json` and `data/sample-rewrite-run.json`. Both runs used build 1.0.5 or 1.0.6 before the published pricing entry becomes active on 2026-12-22, so both rows report `charged: false` while the legacy pricing entry is active.

## Sample run 1: Meta Ad Library search

- **Run ID:** `paJLH2e35wccYZy4P` (SUCCEEDED, build 1.0.6)
- **Dataset:** `oZVZgtuewcVfMJ1wY`
- **Key-value store:** `KQXgKyokoe9mjq8ib`
- **Started:** 2026-12-16T13:50:37.641Z; **finished:** 2026-12-16T13:50:51.124Z
- **Input:** default keyword search with `keyword: "Nike"`, `country: "US"`, `activeStatus: "active"`, `maxVideos: 1`, and no `productBrief`.
- **Result:** one `status: "ok"` row for Fit2Run, The Runner's Superstore (ad ID `965234616610113`, Page ID `153470341405993`).

| Field | Value |
| --- | --- |
| `hook_type` | `visual_demo` |
| `hook_summary` | A runner ties his shoes and starts running energetically on a sunny path, establishing an active running lifestyle. |
| `video_duration_s` | `22.25` |
| `product_reveal_s` | `20.25` |
| `pacing_cuts_per_10s` | `6.74` |
| `shots` | 15 |
| `rewritten_script` | null |
| `latency_s` | `8.91` |
| `charged` | `false` |

### Shot list from run `paJLH2e35wccYZy4P`

| # | Start | End | Shot job | Visual beat |
| --- | --- | --- | --- | --- |
| 1 | 0.0 | 0.75 | `hook` | Close-up of a runner tying his shoes outdoors. |
| 2 | 0.75 | 1.75 | `b_roll` | Low-angle shot of feet running on pavement. |
| 3 | 1.75 | 3.75 | `b_roll` | Runner dancing and jumping on a brick walkway. |
| 4 | 3.75 | 5.0 | `b_roll` | Close-up of runner adjusting his hat and sunglasses. |
| 5 | 5.0 | 6.5 | `b_roll` | Runner sprinting away down a paved path. |
| 6 | 6.5 | 8.5 | `b_roll` | Side tracking shot of runner jogging past palm trees. |
| 7 | 8.5 | 9.75 | `b_roll` | Runner jogging through lush green park scenery. |
| 8 | 9.75 | 11.5 | `social_proof` | Group of runners gathering and greeting each other in a park. |
| 9 | 11.5 | 13.5 | `social_proof` | Group of runners starting off together on a run. |
| 10 | 13.5 | 15.25 | `b_roll` | Rear shot of runners running in tandem along a scenic path. |
| 11 | 15.25 | 16.5 | `b_roll` | Fast cut of runner passing a large tree trunk. |
| 12 | 16.5 | 17.75 | `social_proof` | Runners high-fiving in celebration. |
| 13 | 17.75 | 18.75 | `social_proof` | Runner posing and smiling with friends in the park. |
| 14 | 18.75 | 20.25 | `social_proof` | Runners shaking hands and interacting outdoors. |
| 15 | 20.25 | 22.25 | `cta` | Brand logo displayed over a blurred palm tree background. |

Shot 15 carries the on-screen text "FIT2RUN THE RUNNER'S SUPERSTORE". All shot timestamps are strictly monotonic and non-overlapping, and `6.74` equals `round(15 / 22.25 * 10, 2)`.

### `RUN_SUMMARY` from run `paJLH2e35wccYZy4P`

```json
{
  "model": "gemini-3.5-flash-lite",
  "requested_max_videos": 1,
  "effective_max_videos": 1,
  "free_tier_cap_applied": false,
  "byok_gemini_used": false,
  "product_brief_provided": false,
  "videos_discovered": 1,
  "videos_analyzed": 1,
  "videos_failed": 0,
  "events_charged": {"ad-shot-list": 0, "script-rewrite": 0, "extra-video-minute": 0},
  "avg_latency_s": 8.91,
  "estimated_llm_cost_usd": 0.004352,
  "charge_limit_reached": false,
  "errors": []
}
```

## Sample run 2: product-brief script rewrite

- **Run ID:** `aBrfjbPcmdYalU548` (SUCCEEDED, build 1.0.5)
- **Dataset:** `hoBCsbFDWHI7ef3HT`
- **Key-value store:** `Il8AoioYwF8qCJdBV`
- **Started:** 2026-12-08T10:51:53.488Z; **finished:** 2026-12-08T10:52:10.921Z
- **Input:** keyword search with `productBrief`: "Electrolyte hydration stick for endurance runners; zero sugar, 1000mg sodium, 30-day money-back guarantee."
- **Result:** one `status: "ok"` row for the Jordan page (ad ID `1475782647799186`), 5 seconds, 6 shots, `hook_type: "pattern_interrupt"`, `product_reveal_s: null`, `pacing_cuts_per_10s: 12.0`, `latency_s: 10.53`.

The original `shots` describe a male basketball player in a spotlight. The returned `rewritten_script` keeps the 6-shot pacing and `shot_job` sequence while writing original direction for the hydration product:

| # | Start | End | Shot job | Visual direction | Voiceover line |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.0 | 1.0 | `hook` | Wide shot of an endurance runner standing in a dramatic spotlight holding a hydration stick | Stop letting cramps slow down your run. |
| 2 | 1.0 | 2.0 | `b_roll` | Fast cut, low angle tracking shot of the runner sprinting on a track | Fuel every mile |
| 3 | 2.0 | 3.0 | `b_roll` | Medium shot of runner pushing through fatigue on a long distance path | with advanced electrolytes. |
| 4 | 3.0 | 4.0 | `demo` | Close-up portrait of the runner smiling confidently with water bottle in hand | Feel the difference on day one. |
| 5 | 4.0 | 4.5 | `cta` | Dark minimalist screen with brand logo appearing | (empty) |
| 6 | 4.5 | 5.0 | `cta` | Dark screen with product bundle and website link | Shop now and run further. |

The rewrite is model-generated sample copy for the supplied brief. It is not a competitor ad and should be reviewed before publishing.

## How to read these samples

- Every row includes `status`, `charged`, `source_type`, `ad_id`, `ad_url`, `page_id`, `page_name`, `video_url`, `video_duration_s`, `hook_type`, `hook_summary`, `product_reveal_s`, `pacing_cuts_per_10s`, `shots`, `rewritten_script`, `latency_s`, `error_code`, `error_message`, and `analyzed_at`.
- `data/sample-run.json` and `data/sample-rewrite-run.json` contain the full row objects, inputs, and `RUN_SUMMARY` records retrieved from the public Apify API.
- The video URLs in the sample rows point at Meta CDN links that can expire. They are stored as captured for verification of the sample data only.
- Check the live Apify dataset API for fresh runs and patterns; each run writes its own `RUN_SUMMARY` record.

Related pages: [Output Schema](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/output-schema.md), [Pricing](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/pricing.md), [Live Actor](https://apify.com/benthepythondev/ad-video-shot-list-api).
