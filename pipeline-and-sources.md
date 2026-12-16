# Pipeline and Sources: Meta Ad Video Shot-List Scraper

The Meta Ad Video Shot-List Scraper runs as a single Apify Actor built from Python on a 512 MB container. It resolves public Meta Ad Library video ads or direct public video URLs, streams each video into temporary storage, extracts a structured shot list with Gemini 3.5 Flash-Lite, validates timestamps, and deletes the media file before moving on.

## 1. Input resolution (no Facebook login)

The resolver reads public Meta Ad Library data and accepts three kinds of input:

- **Meta Ad Library URLs** on `facebook.com`, `www.facebook.com`, `m.facebook.com`, or `web.facebook.com` with a path containing `/ads/library`. Query parameters are parsed for `id` (deeplink ad ID), `view_all_page_id` (advertiser Page ID), `q` (keyword), `country`, and `active_status`.
- **Numeric Page IDs** in `pageIds`, up to 10, each queried for public video ads using the selected `country` and `activeStatus`.
- **A keyword search** used only when `videoUrls` and `pageIds` are both empty. The default keyword is `Nike`, the default country is `US`, and the default status is `active`.
- **Direct public video URLs** on any public http or https host when the URL is not a Meta Ad Library URL. Supported formats are MP4, MOV, WebM, and M4V.

The Actor uses the same public GraphQL endpoints as `benthepythondev/meta-ad-library-scraper` through `curl_cffi` with a visitor token. It never uses a Facebook login, cookies, or passwords, and inputs with cookie or password keys are rejected.

Resolution runs in priority order: explicit `videoUrls`, then `pageIds`, then the keyword search. Targets are deduplicated by `ad_id` or `video_url` and capped at `maxVideos`. A Meta Ad Library search follows up to 3 pages of results; a deeplink ad ID fetches 1 page. When a lookup returns no video creative, the Actor writes an uncharged error row with `ad_video_not_found` and continues with other targets.

## 2. URL safety and video download

Before any download, every URL is checked to confirm:

- The scheme is `http` or `https`.
- The host is not `localhost`, `127.0.0.1`, `0.0.0.0`, `::1`, a `.local` or `.internal` name, or a private, loopback, link-local, reserved, or multicast IP.
- DNS resolution does not return a private IP address for the host.

Each video is streamed with `httpx` into a temporary file under `$TMPDIR` using a 25-second timeout and a 50 MB byte cap. The download accepts MIME types for MP4, MOV, WebM, M4V, and generic octet-stream with a video file extension. A 401, 403, 404, or 410 response becomes `video_unavailable`. Other HTTP errors become `video_download_failed`, timeouts become `video_download_timeout`, files below 1 KB become `video_empty`, and files above 50 MB become `video_too_large`. Every failure path deletes any partial file.

## 3. Gemini 3.5 Flash-Lite extraction

Videos up to 18 MB are sent inline as base64 in one Gemini request. Videos between 18 MB and 50 MB are uploaded through the Gemini Files API and the request waits until the file is active. The model is `gemini-3.5-flash-lite` with a structured response schema covering:

- `video_duration_s`, `hook_type`, `hook_summary`, `product_reveal_s`, `pacing_cuts_per_10s`
- `shots` with `shot_number`, `start_s`, `end_s`, `visual_beat`, `voiceover`, `on_screen_text`, `shot_job`
- `rewritten_script` with `shot_number`, `start_s`, `end_s`, `visual_direction`, `voiceover_line`, `on_screen_text`, `shot_job` when `productBrief` is supplied

The prompt asks for sequential, non-overlapping shots covering the full video, a hook classification from the fixed list, a first-3-second hook summary, the product reveal second, and an original script rewrite for the user's product when a brief is supplied. Upstream billing, auth, permission, quota, and 5xx failures return the neutral customer message `analysis_temporarily_unavailable`; other structured output failures return `analysis_failed`. Internal provider details are logged only on the Actor side and are not exposed in dataset rows.

## 4. Validation and normalization

The Actor validates every response before accepting it:

1. The response must contain a non-empty `shots` list.
2. Shot timestamps must be numeric. Each shot is rounded to two decimals, clamped so it starts at or after the previous end, and forced to end after it starts.
3. Duration falls back to the last shot end when missing; a duration at or below zero raises `invalid_duration`.
4. `pacing_cuts_per_10s` is recomputed from shot count and duration.
5. `product_reveal_s` is kept only when between `0` and duration.
6. `hook_type` outside the fixed list becomes `other`.
7. If `productBrief` was supplied, a non-empty monotonic `rewritten_script` is required, otherwise the row fails with `rewrite_missing`.

Any validation failure returns an uncharged error row and the temporary video file is still deleted.

## 5. Temporary storage and cleanup

Video files live only for the length of one extraction. The downloader creates a temp file under `$TMPDIR`, the analyzer reads it, and a `finally` block unlinks it immediately after the model response is parsed. The Actor does not permanently store, cache, or redistribute competitor video files. Only structured JSON output is kept in Apify datasets and key-value stores.

## 6. Deadline, billing, and summary

The main loop runs under a 240-second internal deadline inside the 300-second default run timeout. For each successfully analyzed video, the Actor attempts to charge the `ad-shot-list` event, the optional `script-rewrite` event when a rewrite is returned, and `extra-video-minute` for each started minute beyond 120 seconds when those events exist in the active pricing entry. If the charge limit is reached, analysis stops. Failed and expired videos are never charged.

After the loop, the Actor writes `RUN_SUMMARY` with discovered, analyzed, and failed counts, events charged, average latency, estimated Gemini cost, whether a free-tier cap applied or BYOK was used, and redacted error objects. When zero rows were pushed, a guard writes one `status: "no_results"` row so agents can distinguish an empty result from a failure.

## Sources and related pages

- Live Actor: https://apify.com/benthepythondev/ad-video-shot-list-api
- Apify Markdown mirror: https://apify.com/benthepythondev/ad-video-shot-list-api.md
- Official Apify agent quickstart: https://apify.com/agents.md
- [Input Schema](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/input-schema.md)
- [Output Schema](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/output-schema.md)
- [Data Use and Privacy](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/data-use-and-privacy.md)
