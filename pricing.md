# Pricing: Meta Ad Video Shot-List Scraper

The Meta Ad Video Shot-List Scraper uses Apify pay-per-event pricing with three actor events and no monthly seat fee. Published pricing takes effect on 2026-12-22T11:50:57Z. Failed, expired, private, non-video, oversized, or blocked videos are never charged.

## Published pricing (effective 2026-12-22T11:50:57Z)

| Event | Title | Free / Bronze | Silver | Gold / Platinum / Diamond | When charged |
| --- | --- | --- | --- | --- | --- |
| `ad-shot-list` (primary) | Ad video shot list | `$0.040` | `$0.035` | `$0.030` | Once per successfully analyzed video with a validated monotonic shot list. |
| `script-rewrite` | Product-brief script rewrite | `+$0.020` | `+$0.018` | `+$0.015` | Only when `productBrief` is supplied and `rewritten_script` is returned. |
| `extra-video-minute` | Extra video minute (over 2 min) | `+$0.010` | `+$0.010` | `+$0.010` | Each additional started minute for videos longer than 120 seconds. |

- The primary event is `ad-shot-list`. Each analyzed video carries at most one `ad-shot-list` event.
- `script-rewrite` is additive to `ad-shot-list` and is charged once per video when a product brief produces an original script skeleton.
- `extra-video-minute` counts started minutes beyond 120 seconds: for example, 181 seconds adds 2 minutes and 240 seconds adds 2 minutes.
- Apify also exposes a standard run start event on the platform (about `$0.00005` per GB, minimum one event). The OSS starter's cost cap examples add that buffer, so one video without a brief uses `maxTotalChargeUsd=0.04005` and one video with a brief uses `maxTotalChargeUsd=0.06005`.

## Pricing active on 2026-12-16 (transition window)

The pricing entry active on the snapshot date started on 2026-12-07T12:36:56.000Z and was carried over during the in-place Actor swap. It lists `apify-actor-start`, `listing` ($0.0025 on FREE), and `listing-with-details` ($0.006 on FREE), which are legacy events from the prior Actor in the slot. It does not expose the `ad-shot-list`, `script-rewrite`, or `extra-video-minute` events yet.

Consequences during the window from 2026-12-16 through 2026-12-21:

- The Apify Store header shows the legacy badge "from $2.00 / 1,000 listings".
- Successful analyzed videos return `charged: false` and `RUN_SUMMARY.events_charged` reports zeros for all three ad-video events.
- Failed rows remain `charged: false` as always.
- Starting 2026-12-22T11:50:57Z, the published three-event entry becomes active and successful videos are billed at the published rates.

## Zero-charge guardrails

No charge is applied when a row has `status: "error"` or `status: "no_results"`. Uncharged cases include:

- Meta Ad Library URLs that are expired, inactive, image-only, or have no public video creative (`ad_video_not_found`).
- Private, 401, 403, 404, or 410 video URLs (`video_unavailable`).
- Non-video content types and unsupported files (`unsupported_media_type`).
- Files above the 50 MB processing limit (`video_too_large`), empty files (`video_empty`), download failures (`video_download_failed`), and download timeouts (`video_download_timeout`).
- Invalid structured output, missing shots, non-numeric timestamps, missing duration, or a missing rewrite when `productBrief` was provided (`rewrite_missing`).
- Upstream model service failures (`analysis_failed`, `analysis_temporarily_unavailable`).

## Cost math

| Scenario | Free / Bronze | Gold / Platinum / Diamond |
| --- | --- | --- |
| 1 video, no brief | `$0.04` | `$0.03` |
| 1 video with `productBrief` | `$0.06` | `$0.045` |
| 10 videos, no brief | `$0.40` | `$0.30` |
| 10 videos with `productBrief` | `$0.60` | `$0.45` |
| 100 videos, no brief | `$4.00` | `$3.00` |
| 100 videos with `productBrief` | `$6.00` | `$4.50` |
| 1 video of 240 seconds, no brief | `$0.06` | `$0.05` |

A 240-second video adds 2 started minutes over the 120-second base, so `ad-shot-list` plus `extra-video-minute` costs `$0.04 + 2 x $0.01 = $0.06` on Free or Bronze and `$0.03 + 2 x $0.01 = $0.05` on Gold or above.

## Caps and free-tier limits

- Set `maxTotalChargeUsd` on the run URL to cap spend before the first paid run. The CLI in the OSS starter includes the run start buffer in its estimate and dry-run output.
- Non-paying Apify accounts (`APIFY_USER_IS_PAYING=0`) are capped at 3 videos per run unless `geminiApiKey` (BYOK) is supplied.
- `maxVideos` accepts 1 to 50 and defaults to 1. The Actor clamps values below 1 and above 50.
- Each video is capped at 50 MB. Larger files fail with `video_too_large` and are not charged.
- The default run timeout is 300 seconds with an internal 240-second discovery and analysis deadline.

## Cost examples with a brief

A one-video run with `productBrief` on Free or Bronze costs `$0.06` (`$0.04` shot list plus `$0.02` script rewrite). A 10-video batch with briefs costs `$0.60`. On Silver the same 10-video batch costs `10 x ($0.035 + $0.018) = $0.53`. On Gold, Platinum, or Diamond it costs `10 x ($0.030 + $0.015) = $0.45`.

## Where to pay and manage billing

Billing runs through Apify on the live Actor page: https://apify.com/benthepythondev/ad-video-shot-list-api. The separate pricing tab is https://apify.com/benthepythondev/ad-video-shot-list-api/pricing. You need an Apify account and API token for programmatic runs; no Facebook login or third-party API key is required.
