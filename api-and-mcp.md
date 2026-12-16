# API and MCP: Meta Ad Video Shot-List Scraper

The Actor runs on Apify, so every integration uses standard Apify APIs. You need an Apify account and API token for programmatic runs. The Actor itself needs no Facebook login, cookies, proxies, or third-party API key. The companion MIT starter repository adds a zero-dependency CLI, OpenAPI spec, Postman collection, and agent skill.

## Actor identifiers

- Slug: `benthepythondev/ad-video-shot-list-api`
- Actor ID: `r6TUxUU4amYjg62aC`
- REST base: `https://api.apify.com/v2/acts/benthepythondev~ad-video-shot-list-api`
- Live page: https://apify.com/benthepythondev/ad-video-shot-list-api
- Live Markdown mirror: https://apify.com/benthepythondev/ad-video-shot-list-api.md
- OSS starter repo: https://github.com/benthepythondev00/oss-ad-video-shot-list-api

## REST endpoints

| Action | Method and URL |
| --- | --- |
| Start and wait for dataset items | `POST https://api.apify.com/v2/acts/benthepythondev~ad-video-shot-list-api/run-sync-get-dataset-items?token=<APIFY_TOKEN>` with JSON input body |
| Start a run asynchronously | `POST https://api.apify.com/v2/acts/benthepythondev~ad-video-shot-list-api/runs?token=<APIFY_TOKEN>` with JSON input body |
| Get run status and dataset IDs | `GET https://api.apify.com/v2/actor-runs/<RUN_ID>?token=<APIFY_TOKEN>` |
| List dataset items | `GET https://api.apify.com/v2/datasets/<DATASET_ID>/items?token=<APIFY_TOKEN>&clean=true&format=json` |
| Read run summary | `GET https://api.apify.com/v2/key-value-stores/<STORE_ID>/records/RUN_SUMMARY?token=<APIFY_TOKEN>` |

Add `maxTotalChargeUsd` to the run URL to cap spend before the first paid run. The OSS starter uses `maxTotalChargeUsd=0.04005` for one video without a brief and `0.06005` for one video with a product brief, including the run start buffer.

Apify REST documentation: https://docs.apify.com/api/v2

### Example: synchronous run

```bash
curl -s -X POST \
  "https://api.apify.com/v2/acts/benthepythondev~ad-video-shot-list-api/run-sync-get-dataset-items?token=<APIFY_TOKEN>&maxTotalChargeUsd=0.04005&memory=512&timeout=300" \
  -H "Content-Type: application/json" \
  -d '{
    "videoUrls": ["https://www.facebook.com/ads/library/?id=965234616610113"],
    "maxVideos": 1
  }'
```

### Example: asynchronous run and summary read

```bash
curl -s -X POST \
  "https://api.apify.com/v2/acts/benthepythondev~ad-video-shot-list-api/runs?token=<APIFY_TOKEN>&maxTotalChargeUsd=0.04005" \
  -H "Content-Type: application/json" \
  -d '{"keyword":"Nike","country":"US","activeStatus":"active","maxVideos":1}'

# Response JSON includes data.id, data.defaultDatasetId, and data.defaultKeyValueStoreId.
curl -s "https://api.apify.com/v2/datasets/<DATASET_ID>/items?token=<APIFY_TOKEN>&clean=true&format=json"

curl -s "https://api.apify.com/v2/key-value-stores/<STORE_ID>/records/RUN_SUMMARY?token=<APIFY_TOKEN>"
```

The token is created at https://console.apify.com/settings/integrations (choose **API tokens**, then **Create new token**). Send it as an `Authorization: Bearer <APIFY_TOKEN>` header or a `token` query parameter.

## JavaScript client

Install `apify-client` (`npm install apify-client`). Official docs: https://docs.apify.com/api/client/js/docs.md

```javascript
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const run = await client.actor('benthepythondev/ad-video-shot-list-api').call({
  keyword: 'Nike',
  country: 'US',
  activeStatus: 'active',
  maxVideos: 1,
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
for (const row of items) {
  if (row.status === 'ok') {
    console.log(row.page_name, row.hook_type, row.shots.length, 'shots');
  } else {
    console.log(row.status, row.error_code);
  }
}
```

## Python client

Install `apify-client` (`pip install apify-client`). Official docs: https://docs.apify.com/api/client/python/docs.md

```python
from apify_client import ApifyClient

client = ApifyClient("<APIFY_TOKEN>")
run = client.actor("benthepythondev/ad-video-shot-list-api").call(
    run_input={
        "keyword": "Nike",
        "country": "US",
        "activeStatus": "active",
        "maxVideos": 1,
    }
)
for row in client.dataset(run["defaultDatasetId"]).iterate_items():
    if row.get("status") == "ok":
        print(row["page_name"], row["hook_type"], len(row["shots"]))
    else:
        print(row.get("status"), row.get("error_code"), row.get("charged"))
```

## MCP server setup

Apify exposes Actors through its hosted MCP server. Add this server URL to Claude, Cursor, VS Code, or another MCP client:

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com/?tools=actors,docs,benthepythondev/ad-video-shot-list-api,apify/web-fetch,apify/web-search"
    }
  }
}
```

Included tool groups:

- `actors`: search Actors, inspect Actor details and input schema, and run Actors such as `benthepythondev/ad-video-shot-list-api`.
- `docs`: Apify documentation lookup.
- `benthepythondev/ad-video-shot-list-api`: this Actor's tools and schema.
- `apify/web-fetch` and `apify/web-search`: optional fetch and search helpers.

Apify MCP documentation: https://docs.apify.com/platform/integrations/mcp

Apify agent quickstart (MCP, Agent Skills, clients, REST, and the account-free path): https://apify.com/agents.md

## OSS starter kit files

The companion public MIT repository provides ready-to-run integration artifacts:

| Artifact | Raw URL |
| --- | --- |
| Root llms.txt | https://raw.githubusercontent.com/benthepythondev00/oss-ad-video-shot-list-api/main/llms.txt |
| OpenAPI 3.1 spec | https://raw.githubusercontent.com/benthepythondev00/oss-ad-video-shot-list-api/main/openapi.json |
| Postman collection | https://raw.githubusercontent.com/benthepythondev00/oss-ad-video-shot-list-api/main/postman_collection.json |
| Agent skill `SKILL.md` | https://raw.githubusercontent.com/benthepythondev00/oss-ad-video-shot-list-api/main/SKILL.md |
| APIs.json manifest | https://raw.githubusercontent.com/benthepythondev00/oss-ad-video-shot-list-api/main/apis.json |
| Context7 config | https://raw.githubusercontent.com/benthepythondev00/oss-ad-video-shot-list-api/main/context7.json |

The starter's zero-dependency CLI (`cli/adshot.py`) has three commands: `analyze` (validate, print or enforce a `maxTotalChargeUsd` cap, run synchronously, and optionally write JSON, Markdown, or CSV), `brief` (offline conversion of saved dataset JSON into a Markdown brief or shots CSV), and `estimate` (offline worst-case event cost for a chosen `--max-videos`, `--brief`, `--plan`, `--memory`, and optional `--video-seconds`). Use `--dry-run` before any paid call.

## Scheduling

Use Apify Schedules to run the Actor on a cadence and keep `maxTotalChargeUsd` set so recurring runs have a hard cap. Schedules documentation: https://docs.apify.com/platform/schedules
