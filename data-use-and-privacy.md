# Data Use and Privacy: Meta Ad Video Shot-List Scraper

The Meta Ad Video Shot-List Scraper reads only public data. It queries public Meta Ad Library search results and public video URLs, analyzes each video transiently, and returns structured shot-list JSON. It does not log in to Facebook or Instagram, does not accept cookies or passwords, and does not store or redistribute video files.

## What data is read

- **Public Meta Ad Library results** for the keyword, advertiser Page IDs, or Ad Library URL you supply, using the same public GraphQL endpoints as `benthepythondev/meta-ad-library-scraper` with a visitor token. No authenticated Facebook session is used.
- **Public video URLs** returned by the Ad Library or supplied directly in `videoUrls`. URLs must be public http or https and must not resolve to private, loopback, link-local, or reserved IP addresses.
- **Public ad metadata** exposed in the Ad Library result, such as ad ID, ad URL, Page ID, Page name, and the video URL.

The Actor does not read private messages, private groups, email addresses, phone numbers, or personal profiles. It does not scrape landing pages, pixels, or conversion data, and it does not estimate ad spend or impressions.

## How video files are handled

1. A video is located only during a run, using the URL from the Ad Library result or your input.
2. The video streams into temporary run storage under `$TMPDIR` with a 50 MB cap and a 25-second timeout.
3. The file is sent once to Gemini 3.5 Flash-Lite for structured shot-list extraction. Files up to 18 MB go inline; files from 18 MB to 50 MB use the Gemini Files API.
4. A `finally` block deletes the temporary file immediately after extraction, whether the analysis succeeds or fails.
5. Only structured JSON is written to the Apify dataset and key-value store. The Actor never keeps, caches, or redistributes the source video file.

## What the output contains

Dataset rows contain the ad identifiers, `page_name`, the resolved `video_url`, timing and hook fields, and model-generated descriptions of the video shots. `page_name` and `ad_url` are public advertising metadata. The `visual_beat`, `voiceover`, and `on_screen_text` values are model-assisted descriptions of the public ad and can contain errors. Review them before republishing or relying on them.

Do not use the Actor to build profiles of private individuals, to infer sensitive traits, or to copy a competitor's brand names, trademarks, slogans, or verbatim ad copy into your own ads. The `productBrief` prompt explicitly instructs the model to write original direction for your product without copying competitor brand names, trademarks, slogans, or ad copy, but you remain responsible for reviewing the output.

## Compliance notes

- **Meta terms and robots:** The Actor uses public Ad Library pages and public media URLs. Review Meta's terms and your local legal requirements before running at high volume or storing output long term.
- **GDPR and privacy law:** Ad Library results are public advertising records, but ad creatives can show people. If you process output in a jurisdiction with privacy or data protection rules, treat the output as you would other public marketing data and avoid combining it with personal data without a lawful basis.
- **Apify terms:** Running the Actor is subject to the Apify Store terms. Billing is handled by Apify on the live Actor page.
- **Third-party model:** Video analysis uses Gemini 3.5 Flash-Lite. Do not send private or confidential videos; the Actor accepts public URLs only and rejects cookie or password input fields.
- **Non-affiliation:** This is an independent third-party tool operated by Listingrail. It is not affiliated with, endorsed by, or sponsored by Meta, Facebook, Instagram, or any comparison vendor. "Meta", "Facebook", and "Instagram" are trademarks of their respective owners.

## Your responsibilities

- Verify that the URL or keyword you supply points at public ad data you may analyze.
- Do not attempt to bypass access controls, private content, or regional restrictions.
- Keep downloaded JSON within your own data retention rules.
- State in your own client deliverables that shot breakdowns are model-assisted and reviewed by a human.

## License and verification

This documentation repository is MIT licensed (see `LICENSE`). The Actor and its output data remain subject to the Apify Store terms and applicable law. Verify the committed files with:

```bash
python3 scripts/verify.py
python3 -m unittest discover -s tests -v
```

The verifier checks file structure, twin links, catalog and snapshot consistency, pricing facts, sample reconciliation, JSON-LD, forbidden hosts, and prose hygiene.

## Related pages

- [Live Actor](https://apify.com/benthepythondev/ad-video-shot-list-api)
- [Pipeline and Sources](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/pipeline-and-sources.md)
- [Input Schema](https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/input-schema.md)
- [OSS starter](https://github.com/benthepythondev00/oss-ad-video-shot-list-api)
- [Operator: Listingrail](https://listingrail.com/)
