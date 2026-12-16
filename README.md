# Meta Ad Video Shot-List Scraper: llms.txt and Markdown Twins

Machine-readable documentation for the **Meta Ad Video Shot-List Scraper - Hook, Script & Brief API**, a pay-per-event Apify Actor that turns public Meta Ad Library video ads and direct MP4, MOV, WebM, or M4V URLs into structured shot-list JSON in one pass. Each analyzed video returns monotonic `start_s` and `end_s` cut timestamps, `visual_beat`, `voiceover`, `on_screen_text`, `shot_job`, `hook_type`, `hook_summary`, `product_reveal_s`, and `pacing_cuts_per_10s`, plus an optional original `rewritten_script` when you pass a `productBrief`.

The live product and checkout are on the Apify Store: [benthepythondev/ad-video-shot-list-api](https://apify.com/benthepythondev/ad-video-shot-list-api?utm_source=github&utm_medium=llms_txt&utm_campaign=ad-video-shot-list-api-llms). Actor ID: `r6TUxUU4amYjg62aC`. This repository provides a root `llms.txt`, focused Markdown twins, a single-file `llms-full.txt`, structured `catalog.json`, JSON-LD `schema.json`, and verified sample rows from real runs. It is operated by [Listingrail](https://listingrail.com/).

## Quick links for AI agents

- Root agent index: [llms.txt](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/llms.txt)
- Single-file complete reference: [llms-full.txt](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/llms-full.txt)
- Structured JSON catalog: [catalog.json](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/catalog.json)
- JSON-LD structured data: [schema.json](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/schema.json)
- Live Actor page and checkout: [https://apify.com/benthepythondev/ad-video-shot-list-api](https://apify.com/benthepythondev/ad-video-shot-list-api)
- Live Apify Markdown mirror: [ad-video-shot-list-api.md](https://apify.com/benthepythondev/ad-video-shot-list-api.md)
- Actor pricing tab: [https://apify.com/benthepythondev/ad-video-shot-list-api/pricing](https://apify.com/benthepythondev/ad-video-shot-list-api/pricing)
- Apify MCP server with this Actor enabled: [https://mcp.apify.com/?tools=actors,docs,benthepythondev/ad-video-shot-list-api,apify/web-fetch,apify/web-search](https://mcp.apify.com/?tools=actors,docs,benthepythondev/ad-video-shot-list-api,apify/web-fetch,apify/web-search)
- Companion OSS starter repository (CLI, OpenAPI, Postman, SKILL.md): [github.com/benthepythondev00/oss-ad-video-shot-list-api](https://github.com/benthepythondev00/oss-ad-video-shot-list-api)
- Repository: [github.com/benthepythondev00/ad-video-shot-list-api-llms](https://github.com/benthepythondev00/ad-video-shot-list-api-llms)

## Snapshot

- Snapshot date: 2026-12-16.
- Actor build: 1.0.7 (build ID `hmIP2lDpRz3xO7i7r`, finished 2026-12-16T13:51:46.835Z).
- Published pricing (effective 2026-12-22T11:50:57Z): `ad-shot-list` $0.04 per analyzed video on Free and Bronze ($0.035 Silver, $0.03 Gold, Platinum, and Diamond); `script-rewrite` adds $0.02 ($0.018 Silver, $0.015 Gold+) when `productBrief` returns a rewrite; `extra-video-minute` adds $0.01 per started minute over 120 seconds. No monthly seat fee.
- Pricing active on 2026-12-16 (started 2026-12-07T12:36:56Z): a legacy pricing entry carried over from the prior Actor in the same Apify slot. The Store header shows "from $2.00 / 1,000 listings" and successful runs report `charged: false` until the published entry becomes active on 2026-12-22. Failed rows are never charged.
- Real sample run `paJLH2e35wccYZy4P` (2026-12-16, build 1.0.6): 1 analyzed video, 15 monotonic shots, 22.25 seconds, `hook_type: "visual_demo"`, `product_reveal_s: 20.25`, `pacing_cuts_per_10s: 6.74`.
- Real script-rewrite sample run `aBrfjbPcmdYalU548` (2026-12-08, build 1.0.5): 5-second video, 6 shots, 6 original `rewritten_script` entries from a `productBrief`.
- Inputs: 9 optional fields. Running `{}` searches Meta Ad Library for the keyword `Nike` in `US` and analyzes 1 video without a Facebook login or third-party API key.

## Core Markdown twins

| File | Purpose |
| --- | --- |
| [overview.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/overview.md) | What the Actor does, who uses it, the pipeline, live run evidence, and pricing summary. |
| [pricing.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/pricing.md) | Published pricing effective 2026-12-22, the pricing entry active on 2026-12-16, free events, caps, and cost math. |
| [quickstart.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/quickstart.md) | Run in the Apify Console, CLI, REST API, JavaScript, Python, MCP, or the OSS starter CLI. |
| [input-schema.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/input-schema.md) | All 9 input fields, defaults, ranges, examples, and validation behavior. |
| [output-schema.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/output-schema.md) | Dataset row fields, shot fields, rewritten script fields, `RUN_SUMMARY` fields, views, and error codes. |
| [hook-types.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/hook-types.md) | The 9 hook types, 10 shot job roles, pacing formula, product reveal second, and timestamp normalization. |
| [pipeline-and-sources.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/pipeline-and-sources.md) | Public Meta Ad Library resolution, SSRF checks, transient video streaming, Gemini extraction, and cleanup. |
| [api-and-mcp.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/api-and-mcp.md) | REST endpoints, client libraries, MCP setup, OSS starter kit files, and scheduling. |
| [sample-data.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/sample-data.md) | Two real rows from public runs, including a 15-shot breakdown and a 6-shot product-brief rewrite. |
| [comparison.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/comparison.md) | Cost and capability comparison with tubetext, steadyfetch, apimy, and Foreplay as recorded 2026-12-08. |
| [use-cases.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/use-cases.md) | Creative teardown, script drafts, category hook analysis, n8n workflows, and AI agent research. |
| [faq.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/faq.md) | Direct answers on setup, pricing, zero-charge guardrails, timestamps, privacy, caps, and billing. |
| [data-use-and-privacy.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/data-use-and-privacy.md) | Public-data provenance, transient media handling, compliance notes, license, and verification. |

## Setup and install

No install is needed to run the Actor: open the [Actor page](https://apify.com/benthepythondev/ad-video-shot-list-api), click **Try for free**, and run it with the default input.

Command line:

```bash
npm install -g apify-cli
apify login
apify call benthepythondev/ad-video-shot-list-api --input '{"keyword":"Nike","country":"US","activeStatus":"active","maxVideos":1}'
```

REST API with a $0.04005 cap for one video:

```bash
curl -s -X POST \
  "https://api.apify.com/v2/acts/benthepythondev~ad-video-shot-list-api/run-sync-get-dataset-items?token=<APIFY_TOKEN>&maxTotalChargeUsd=0.04005&memory=512&timeout=300" \
  -H "Content-Type: application/json" \
  -d '{"keyword":"Nike","country":"US","activeStatus":"active","maxVideos":1}'
```

Python client (`pip install apify-client`):

```python
from apify_client import ApifyClient

client = ApifyClient("<APIFY_TOKEN>")
run = client.actor("benthepythondev/ad-video-shot-list-api").call(
    run_input={"keyword": "Nike", "country": "US", "activeStatus": "active", "maxVideos": 1}
)
for row in client.dataset(run["defaultDatasetId"]).iterate_items():
    if row.get("status") == "ok":
        print(row["page_name"], row["hook_type"], len(row["shots"]), row["pacing_cuts_per_10s"])
```

Use the free MIT OSS starter for a zero-dependency Python CLI, OpenAPI 3.1 spec, Postman collection, schemas, and `SKILL.md`:

```bash
git clone https://github.com/benthepythondev00/oss-ad-video-shot-list-api.git
cd oss-ad-video-shot-list-api
python3 cli/adshot.py estimate --max-videos 1
python3 cli/adshot.py analyze --keyword Nike --max-videos 1 --dry-run
```

See [quickstart.md](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/quickstart.md) for JavaScript, MCP, asynchronous runs, and product-brief examples.

## Verify this repository

```bash
python3 scripts/verify.py
python3 -m unittest discover -s tests -v
```

`verify.py` checks file structure, twin links, catalog and snapshot counts, pricing facts, sample-run reconciliation, JSON-LD types, forbidden hosts, and prose hygiene. The tests cover product facts, pricing, inputs, outputs, sample rows, links, and the README.

## Attribution

- Product and checkout: [Meta Ad Video Shot-List Scraper on Apify](https://apify.com/benthepythondev/ad-video-shot-list-api)
- Operator: [Listingrail](https://listingrail.com/)
- Companion free starter kit: [oss-ad-video-shot-list-api](https://github.com/benthepythondev00/oss-ad-video-shot-list-api)
- Data sources: public [Meta Ad Library](https://www.facebook.com/ads/library/) results and public video URLs only.
- Independent tool, not affiliated with or endorsed by Meta, Facebook, or Instagram.

## License

MIT for this documentation repository. The Actor and its output data remain subject to the Apify Store terms and applicable privacy law.
