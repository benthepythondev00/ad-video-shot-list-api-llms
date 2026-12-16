# Hook Types, Shot Jobs, and Pacing: Meta Ad Video Shot-List Scraper

The Actor turns each analyzed video into a short list of sequential shots and classifies the opening hook. This page defines the fixed `hook_type` list, the common `shot_job` roles, and the deterministic ways `pacing_cuts_per_10s` and `product_reveal_s` are computed.

## One of 9 hook types

`hook_type` is always a lowercase value from this fixed list. If the model returns anything else, the Actor normalizes it to `other`.

| Hook type | What it describes |
| --- | --- |
| `pattern_interrupt` | A sudden visual or audio break, such as a hard cut, loud sound, bold caption, or unexpected action in the first seconds. |
| `problem_agitation` | Opens by naming a painful problem and amplifying the frustration before presenting a solution. |
| `curiosity_gap` | Opens with a question, incomplete story, or withheld detail that makes the viewer keep watching. |
| `social_proof` | Leads with customers, reviews, crowds, results, or social validation. |
| `direct_offer` | States the product, discount, or deal immediately. |
| `visual_demo` | Shows the product or the use moment in action as the opening hook. |
| `contrarian_claim` | Opens with a surprising or against-the-grain statement that challenges common advice. |
| `ugc_testimonial` | Opens with a creator-style first-person testimonial or reaction. |
| `other` | None of the above or a mixed opening. |

`hook_summary` is a short plain-language description of the first 3 seconds, such as the visible action plus any opening line.

## Shot job roles

`shot_job` labels each shot's structural job in the ad. The prompt suggests these 10 roles and normalizes unknown values to `b_roll`, so treat the field as a lowercase label rather than a closed enum.

| `shot_job` | Role in the ad structure |
| --- | --- |
| `hook` | First-second attention grab. |
| `problem` | Names the problem the viewer has. |
| `agitation` | Shows the cost or frustration of that problem. |
| `product_reveal` | First clear appearance of the advertised product or app. |
| `demo` | Shows how the product works or is used. |
| `social_proof` | Customers, reviews, counts, or results. |
| `objection_handle` | Answers a reason not to buy. |
| `offer` | Price, bundle, guarantee, or promotion. |
| `cta` | Final call to action, logo, URL, or shop prompt. |
| `b_roll` | Supporting or transition footage. |

## Pacing: `pacing_cuts_per_10s`

The Actor computes pacing deterministically, so the same shots and duration always give the same number:

`pacing_cuts_per_10s = round((number of shots / video_duration_s) * 10, 2)`

Examples from the sample runs:

- A 22.25-second video with 15 shots gives `(15 / 22.25) * 10 = 6.74157`, rounded to `6.74`.
- A 5-second video with 6 shots gives `(6 / 5) * 10 = 12.0`.

Higher values mean more cuts per 10 seconds. Use it with shot count and duration rather than alone, because very short videos can produce high pacing numbers with only a few shots.

## Product reveal: `product_reveal_s`

`product_reveal_s` is the second when the advertised product or app first appears on screen, rounded to two decimals. It is kept only when the value falls between `0` and `video_duration_s`. If the product never appears or the model returns an out-of-range value, the field is null.

- `0` means the product is visible at the start.
- A value near the end (for example `20.25` in a 22.25-second ad) means a late reveal.
- Null means no reliable product appearance was detected.

## Monotonic timestamp normalization

The model returns sequential shots covering `0` to the video duration, and the Actor enforces strict order before saving:

1. Every `start_s` and `end_s` is rounded to two decimals.
2. `start_s` is clamped to at least `0` and at least the previous shot's `end_s`.
3. `end_s` is raised to at least `start_s + 0.5` when it is at or before `start_s`.
4. `shot_number` is reassigned sequentially from 1 after normalization.
5. If duration is missing, the last shot's `end_s` is used as duration. A duration at or below `0` fails validation and returns an uncharged error row.

The result is non-overlapping and strictly monotonic: each shot's `end_s` is greater than its `start_s`, and each following shot starts at or after the previous end.

## Script rewrite uses the same structure

When `productBrief` is supplied, the prompt tells the model to keep the pacing and `shot_job` sequence as a blueprint and write original `rewritten_script` entries for the user's own product. The prompt explicitly forbids copying competitor brand names, trademarks, slogans, or verbatim ad copy. Each rewritten entry carries `visual_direction`, `voiceover_line`, `on_screen_text`, and `shot_job` with its own normalized `start_s` and `end_s`. Treat the rewrite as a draft skeleton and review it before publishing.

See [sample-data.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/sample-data.md) for real shot and rewrite entries, and [output-schema.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/output-schema.md) for field types.
