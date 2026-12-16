# Input Schema: Meta Ad Video Shot-List Scraper

The Actor has 9 optional input fields and no required fields. With an empty input `{}` it searches the public Meta Ad Library for active video ads matching the default keyword `Nike` in country `US` and analyzes 1 video.

## Input fields

| Field | Type | Default | Limits and behavior |
| --- | --- | --- | --- |
| `videoUrls` | `string[]` | `[]` | Public MP4, MOV, WebM, or M4V URLs and/or public Meta Ad Library URLs. Meta Ad Library URLs may use `?id=<numeric>`, `?view_all_page_id=<numeric>`, or `?q=<keyword>`. Each URL must be public http or https; localhost, private IPs, `.local`, and `.internal` hosts are rejected. |
| `pageIds` | `string[]` | `[]` | Up to 10 numeric Meta advertiser Page IDs. More than 10 items or any non-numeric string fails validation. Duplicate IDs are removed. |
| `keyword` | `string` | `"Nike"` | Meta Ad Library search keyword used only when `videoUrls` and `pageIds` are both empty. Must be 1 to 200 characters when used. |
| `country` | `string` | `"US"` | Two-letter ISO country code such as `US`, `GB`, or `DE`, or `ALL`. Uppercased before use; other values fail validation. |
| `activeStatus` | `string` | `"active"` | One of `active`, `inactive`, or `all`. Other values fail validation. |
| `maxVideos` | `integer` | `1` | 1 to 50. Values are clamped to the range. Non-paying Apify accounts (`APIFY_USER_IS_PAYING=0`) are capped at 3 videos per run unless `geminiApiKey` is supplied. |
| `productBrief` | `string` | `""` | Optional description of your own product, target buyer, and offer. Non-empty text requests an original `rewritten_script` skeleton and adds the `script-rewrite` event price when the rewrite is returned. |
| `geminiApiKey` | `string` (secret) | unset | Optional BYOK Google AI Studio key. Lifts the 3-video free-tier cap for non-paying Apify accounts up to `maxVideos`. Never written to dataset rows. |
| `proxyConfiguration` | `object` | unset | Optional Apify proxy configuration used for deeper Meta Ad Library pagination. |

## Input precedence

The resolver collects targets in this order and deduplicates by `ad_id` or `video_url`:

1. Explicit `videoUrls`. A URL on a `facebook.com` ads library path is treated as a Meta Ad Library lookup; any other public http or https URL is treated as a direct video URL.
2. Explicit `pageIds`, each queried for public video ads in `country` with `activeStatus`.
3. Keyword search when both `videoUrls` and `pageIds` are empty, using `keyword`, `country`, and `activeStatus`.

Resolution stops once `maxVideos` targets are collected or the internal deadline is reached. Meta Ad Library searches fetch up to 3 pages of results (1 page for a deeplink ad ID).

## Example inputs

Default keyword search:

```json
{
  "keyword": "Nike",
  "country": "US",
  "activeStatus": "active",
  "maxVideos": 1
}
```

Meta Ad Library URL with a product-brief rewrite:

```json
{
  "videoUrls": ["https://www.facebook.com/ads/library/?id=965234616610113"],
  "maxVideos": 1,
  "productBrief": "Electrolyte hydration stick for endurance runners; zero sugar, 1000mg sodium, 30-day money-back guarantee."
}
```

Direct video URL and advertiser Page ID:

```json
{
  "videoUrls": ["https://example.com/public-ad-sample.mp4"],
  "pageIds": ["153470341405993"],
  "country": "US",
  "activeStatus": "active",
  "maxVideos": 3
}
```

## Credentials are rejected by design

The Actor never accepts Facebook or Meta logins, cookies, or passwords. Passing any key named `cookies`, `cookie`, `fb_cookie`, `facebookCookie`, `sessionCookie`, `password`, or `fbPassword`, or any key containing `cookie` or `password`, raises a validation error and stops the run. Only public Meta Ad Library data and public video URLs are read.

## Validation behavior

- An invalid URL in `videoUrls` does not stop the run. It writes an uncharged `status: "error"` row with `error_code: "invalid_url"`.
- A Meta Ad Library URL with non-numeric `id` or `view_all_page_id` writes an uncharged `error` row with `error_code: "invalid_ad_library_url"`.
- A valid Meta Ad Library lookup that finds no public video creative writes an uncharged `error` row with `error_code: "ad_video_not_found"`.
- A whole-run validation failure (invalid `country`, invalid `activeStatus`, more than 10 or non-numeric `pageIds`, empty or overlong `keyword`, or forbidden credential keys) fails the run before analysis and charges no events.
- `maxVideos` below 1 is raised to 1 and above 50 is lowered to 50.

## Related fields and limits

- Each video is capped at 50 MB (52,428,800 bytes), with an 18 MB inline request fast path and Gemini Files API upload for 18 MB to 50 MB.
- Download timeout is 25 seconds per video. Run timeout is 300 seconds by default, and the Actor stops discovery and analysis work at an internal 240-second deadline.
- Secret `geminiApiKey` values are used only for the model request and are excluded from dataset rows, logs, and `RUN_SUMMARY` errors.
- See [output-schema.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/output-schema.md) for the fields each input produces.
