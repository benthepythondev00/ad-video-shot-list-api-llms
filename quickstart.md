# Quickstart: Run the Meta Ad Video Shot-List Scraper

No Facebook login, cookies, proxies, or third-party API key are required. Pass a public Meta Ad Library URL, a keyword, up to 10 advertiser Page IDs, or direct public video URLs. Start with `maxVideos: 1` to confirm the input resolves, then scale to batches of up to 50.

## Option 1: Apify Console (no code)

1. Open https://apify.com/benthepythondev/ad-video-shot-list-api.
2. Click **Try for free** or **Start** if you are signed in to Apify.
3. Keep the default input `{"keyword": "Nike", "country": "US", "activeStatus": "active", "maxVideos": 1}` or paste a Meta Ad Library URL in `videoUrls`.
4. Click **Start**. A one-video run usually finishes in under 30 seconds; the default timeout is 300 seconds.
5. Open the **Dataset** tab for analyzed rows and **Key-value store** for the `RUN_SUMMARY` record.

## Option 2: Apify CLI

```bash
npm install -g apify-cli
apify login
apify call benthepythondev/ad-video-shot-list-api --input '{
  "keyword": "Nike",
  "country": "US",
  "activeStatus": "active",
  "maxVideos": 1
}'
```

Product-brief rewrite example:

```bash
apify call benthepythondev/ad-video-shot-list-api --input '{
  "videoUrls": ["https://www.facebook.com/ads/library/?id=965234616610113"],
  "maxVideos": 1,
  "productBrief": "Electrolyte hydration stick for endurance runners; zero sugar, 1000mg sodium, 30-day money-back guarantee."
}'
```

## Option 3: REST API

Synchronous run with a spend cap of $0.04005 for one video (the extra $0.00005 covers the run start buffer):

```bash
curl -s -X POST \
  "https://api.apify.com/v2/acts/benthepythondev~ad-video-shot-list-api/run-sync-get-dataset-items?token=<APIFY_TOKEN>&maxTotalChargeUsd=0.04005&memory=512&timeout=300" \
  -H "Content-Type: application/json" \
  -d '{"keyword":"Nike","country":"US","activeStatus":"active","maxVideos":1}'
```

One video with a product brief uses a $0.06005 cap:

```bash
curl -s -X POST \
  "https://api.apify.com/v2/acts/benthepythondev~ad-video-shot-list-api/run-sync-get-dataset-items?token=<APIFY_TOKEN>&maxTotalChargeUsd=0.06005" \
  -H "Content-Type: application/json" \
  -d '{
    "videoUrls": ["https://www.facebook.com/ads/library/?id=965234616610113"],
    "maxVideos": 1,
    "productBrief": "Electrolyte hydration stick for endurance runners; zero sugar, 1000mg sodium, 30-day money-back guarantee."
  }'
```

Asynchronous run and dataset read:

```bash
curl -s -X POST \
  "https://api.apify.com/v2/acts/benthepythondev~ad-video-shot-list-api/runs?token=<APIFY_TOKEN>&maxTotalChargeUsd=0.04005" \
  -H "Content-Type: application/json" \
  -d '{"keyword":"Nike","country":"US","activeStatus":"active","maxVideos":1}'
# Response contains data.id, data.status, data.defaultDatasetId, and data.defaultKeyValueStoreId
curl -s "https://api.apify.com/v2/datasets/<DATASET_ID>/items?token=<APIFY_TOKEN>&clean=true&format=json"
curl -s "https://api.apify.com/v2/key-value-stores/<STORE_ID>/records/RUN_SUMMARY?token=<APIFY_TOKEN>"
```

## Option 4: JavaScript client

```bash
npm install apify-client
```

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
    console.log(row.page_name, row.hook_type, row.shots.length, 'shots', row.pacing_cuts_per_10s);
  } else {
    console.log(row.status, row.error_code, 'charged:', row.charged);
  }
}
```

## Option 5: Python client

```bash
pip install apify-client
```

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
        print(row["page_name"], row["hook_type"], len(row["shots"]), row["pacing_cuts_per_10s"])
    else:
        print(row.get("status"), row.get("error_code"), row.get("charged"))
```

## Option 6: Apify MCP server

Add the hosted Apify MCP server with this Actor enabled to your MCP client:

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com/?tools=actors,docs,benthepythondev/ad-video-shot-list-api,apify/web-fetch,apify/web-search"
    }
  }
}
```

The `benthepythondev/ad-video-shot-list-api` tool group exposes the Actor's tools and input schema to the client. Apify MCP documentation: https://docs.apify.com/platform/integrations/mcp

## Option 7: OSS starter CLI (free MIT kit)

The companion starter repository includes a zero-dependency Python 3.9+ CLI, OpenAPI 3.1 spec, Postman collection, schemas, and an agent skill:

```bash
git clone https://github.com/benthepythondev00/oss-ad-video-shot-list-api.git
cd oss-ad-video-shot-list-api
export APIFY_TOKEN="apify_api_..."
python3 cli/adshot.py estimate --max-videos 1
python3 cli/adshot.py analyze --keyword Nike --max-videos 1 --dry-run
python3 cli/adshot.py analyze --keyword Nike --max-videos 1 --out-markdown brief.md --out-csv shots.csv
```

Use `--dry-run` or `estimate` to print the request and worst-case cap before any paid call. The CLI also supports `brief rows.json --markdown brief.md --csv shots.csv` for converting saved dataset JSON offline.

## Scheduling

Use Apify Schedules to run the Actor on a cadence. Each scheduled run writes its own dataset and `RUN_SUMMARY` record. Set `maxTotalChargeUsd` on the schedule's run options or through the Console so recurring runs cannot exceed the planned spend. Schedules documentation: https://docs.apify.com/platform/schedules

## Read the live Actor page

- Product and checkout: https://apify.com/benthepythondev/ad-video-shot-list-api
- Live Markdown mirror: https://apify.com/benthepythondev/ad-video-shot-list-api.md
- Pricing tab: https://apify.com/benthepythondev/ad-video-shot-list-api/pricing
