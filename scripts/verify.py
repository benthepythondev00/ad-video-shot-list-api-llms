#!/usr/bin/env python3
"""Offline validator for the Meta Ad Video Shot-List Scraper llms.txt bundle.

Checks file structure, twin links, catalog and snapshot consistency, pricing facts,
forbidden hosts and prose hygiene, JSON-LD, and sample-run reconciliation. Exits non-zero
on the first failure.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW_BASE = "https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/"
CANONICAL = "https://apify.com/benthepythondev/ad-video-shot-list-api"
ACTOR_ID = "r6TUxUU4amYjg62aC"
SNAPSHOT_DATE = "2026-12-16"
BUILD = "1.0.7"

ALLOWED_HOSTS = {
    "apify.com",
    "api.apify.com",
    "console.apify.com",
    "docs.apify.com",
    "mcp.apify.com",
    "raw.githubusercontent.com",
    "github.com",
    "listingrail.com",
    "www.facebook.com",
    "facebook.com",
    "www.foreplay.co",
    "example.com",
}

FORBIDDEN_PHRASES = (
    "github.io",
    "delve",
    "tapestry",
    "it's worth noting",
    "moreover,",
    "furthermore,",
    "game-changer",
    "unlock the power",
    "seamlessly",
)

REQUIRED_FILES = (
    "README.md",
    "LICENSE",
    ".gitignore",
    "llms.txt",
    "llms-full.txt",
    "catalog.json",
    "schema.json",
    "data/snapshot.json",
    "data/sample-run.json",
    "data/sample-rewrite-run.json",
)

EXPECTED_INPUTS = (
    "videoUrls",
    "pageIds",
    "keyword",
    "country",
    "activeStatus",
    "maxVideos",
    "productBrief",
    "geminiApiKey",
    "proxyConfiguration",
)

EXPECTED_DATASET_FIELDS = (
    "status",
    "charged",
    "source_type",
    "ad_id",
    "ad_url",
    "page_id",
    "page_name",
    "video_url",
    "video_duration_s",
    "hook_type",
    "hook_summary",
    "product_reveal_s",
    "pacing_cuts_per_10s",
    "shots",
    "rewritten_script",
    "latency_s",
    "error_code",
    "error_message",
    "analyzed_at",
)

EXPECTED_SHOT_FIELDS = (
    "shot_number",
    "start_s",
    "end_s",
    "visual_beat",
    "voiceover",
    "on_screen_text",
    "shot_job",
)

EXPECTED_SCRIPT_FIELDS = (
    "shot_number",
    "start_s",
    "end_s",
    "visual_direction",
    "voiceover_line",
    "on_screen_text",
    "shot_job",
)

EXPECTED_SUMMARY_FIELDS = (
    "model",
    "requested_max_videos",
    "effective_max_videos",
    "free_tier_cap_applied",
    "byok_gemini_used",
    "product_brief_provided",
    "videos_discovered",
    "videos_analyzed",
    "videos_failed",
    "events_charged",
    "avg_latency_s",
    "estimated_llm_cost_usd",
    "charge_limit_reached",
    "errors",
)

EXPECTED_HOOK_TYPES = (
    "pattern_interrupt",
    "problem_agitation",
    "curiosity_gap",
    "social_proof",
    "direct_offer",
    "visual_demo",
    "contrarian_claim",
    "ugc_testimonial",
    "other",
)

EXPECTED_SHOT_JOBS = (
    "hook",
    "problem",
    "agitation",
    "product_reveal",
    "demo",
    "social_proof",
    "objection_handle",
    "offer",
    "cta",
    "b_roll",
)

EXPECTED_TWINS = 13
EXPECTED_FAQ = 15
TIERS = ("FREE", "BRONZE", "SILVER", "GOLD", "PLATINUM", "DIAMOND")


def fail(message: str) -> None:
    raise SystemExit(f"Validation failed: {message}")


def load_json(rel: str) -> dict:
    path = ROOT / rel
    if not path.is_file():
        fail(f"missing file {rel}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"invalid JSON in {rel}: {exc}")


def check_structure() -> None:
    for rel in REQUIRED_FILES:
        if not (ROOT / rel).is_file():
            fail(f"missing required file {rel}")
    for path in list(ROOT.rglob("*.md")) + [ROOT / "llms.txt", ROOT / "llms-full.txt"]:
        text = path.read_text(encoding="utf-8")
        if "\u2014" in text or "\u2013" in text:
            fail(f"em or en dash found in {path.relative_to(ROOT)}")
        low = text.lower()
        for phrase in FORBIDDEN_PHRASES:
            if phrase in low:
                fail(f"forbidden phrase {phrase!r} in {path.relative_to(ROOT)}")


def check_urls(text: str, label: str) -> None:
    urls = re.findall(r"https?://[^\s)\]\"'<>`]+", text)
    for url in urls:
        host = urlparse(url).hostname or ""
        if host.endswith("github.io"):
            fail(f"retired github.io host in {label}: {url}")
        if host not in ALLOWED_HOSTS:
            fail(f"unexpected host {host!r} in {label}: {url}")


def check_twins(catalog: dict) -> list[str]:
    twins = catalog.get("docs", {}).get("twins", [])
    if len(twins) != EXPECTED_TWINS or catalog.get("docs", {}).get("twins_count") != EXPECTED_TWINS:
        fail(f"expected {EXPECTED_TWINS} twins in catalog")
    paths = [item["path"] for item in twins]
    if len(set(paths)) != len(paths):
        fail("duplicate twin path in catalog")
    for item in twins:
        rel = item["path"]
        path = ROOT / rel
        if not path.is_file():
            fail(f"missing twin {rel}")
        text = path.read_text(encoding="utf-8")
        if not text.startswith("# "):
            fail(f"twin {rel} does not start with an H1")
        if len(text) < 900:
            fail(f"twin {rel} looks thin ({len(text)} chars)")
        if item.get("url") != RAW_BASE + rel:
            fail(f"catalog URL mismatch for {rel}")
        check_urls(text, rel)
    return paths


def check_links_inside_repo(text: str, label: str, catalog_paths: set[str]) -> None:
    for target in re.findall(re.escape(RAW_BASE) + r"([A-Za-z0-9._/\-]+)", text):
        target = target.rstrip(".")
        if target not in catalog_paths and not (ROOT / target).is_file():
            fail(f"broken raw repository link in {label}: {target}")


def check_tier_prices(events: dict, name: str, expected: dict[str, float]) -> None:
    if name not in events:
        fail(f"pricing event {name} missing")
    tiers = events[name].get("tier_prices_usd", {})
    if set(tiers) != set(TIERS):
        fail(f"pricing tiers mismatch for {name}: {sorted(tiers)}")
    for tier in TIERS:
        if abs(tiers[tier] - expected[tier]) > 1e-12:
            fail(f"pricing mismatch for {name} {tier}: {tiers[tier]} != {expected[tier]}")


def check_catalog_and_snapshot() -> tuple[dict, dict]:
    catalog = load_json("catalog.json")
    snapshot = load_json("data/snapshot.json")
    product = catalog["product"]
    snap_product = snapshot["product"]

    for key in ("name", "store_title", "actor_name", "actor_id", "canonical_url", "markdown_url", "build", "categories"):
        if product.get(key) != snap_product.get(key):
            fail(f"catalog product.{key} differs from snapshot")
    if product["actor_id"] != ACTOR_ID:
        fail("actor_id mismatch")
    if product["actor_name"] != "ad-video-shot-list-api":
        fail("actor_name mismatch")
    if product["canonical_url"] != CANONICAL:
        fail("canonical_url mismatch")
    if product["build"] != BUILD:
        fail("build mismatch")
    if product["categories"] != ["AI", "MARKETING", "SOCIAL_MEDIA"]:
        fail("categories mismatch")
    if product["snapshot_date"] != SNAPSHOT_DATE or snapshot["snapshot_date"] != SNAPSHOT_DATE:
        fail("snapshot date mismatch")
    if product["operator"] != "Listingrail" or product["operator_url"] != "https://listingrail.com/":
        fail("operator mismatch")
    if product["stats"]["totalRuns"] != 169 or product["stats"]["totalUsers"] != 1:
        fail("product stats mismatch")
    if product["stats"]["publicActorRunStats30Days"] != {
        "ABORTED": 0,
        "FAILED": 0,
        "SUCCEEDED": 29,
        "TIMED-OUT": 0,
        "TOTAL": 29,
    }:
        fail("30-day run stats mismatch")

    pricing = catalog["pricing"]
    if pricing != snapshot["pricing"]:
        fail("catalog pricing differs from snapshot pricing")
    if pricing["model"] != "PAY_PER_EVENT":
        fail("pricing model mismatch")
    scheduled = pricing["scheduled"]
    if scheduled["effective_at"] != "2026-12-22T11:50:57.000Z":
        fail("scheduled pricing effective_at changed")
    if set(scheduled["events"]) != {"ad-shot-list", "script-rewrite", "extra-video-minute"}:
        fail(f"unexpected scheduled pricing events: {sorted(scheduled['events'])}")
    check_tier_prices(
        scheduled["events"],
        "ad-shot-list",
        {"FREE": 0.04, "BRONZE": 0.04, "SILVER": 0.035, "GOLD": 0.03, "PLATINUM": 0.03, "DIAMOND": 0.03},
    )
    check_tier_prices(
        scheduled["events"],
        "script-rewrite",
        {"FREE": 0.02, "BRONZE": 0.02, "SILVER": 0.018, "GOLD": 0.015, "PLATINUM": 0.015, "DIAMOND": 0.015},
    )
    check_tier_prices(
        scheduled["events"],
        "extra-video-minute",
        {tier: 0.01 for tier in TIERS},
    )
    active = pricing["active"]
    if active["started_at"] != "2026-12-07T12:36:56.000Z":
        fail("active pricing started_at changed")
    if set(active["events"]) != {"apify-actor-start", "listing", "listing-with-details"}:
        fail(f"unexpected active pricing events: {sorted(active['events'])}")
    if active["events"]["listing"]["tier_prices_usd"]["FREE"] != 0.0025:
        fail("active listing FREE price mismatch")
    if active["events"]["listing-with-details"]["tier_prices_usd"]["FREE"] != 0.006:
        fail("active listing-with-details FREE price mismatch")
    if pricing["store_badge"] != "from $2.00 / 1,000 listings":
        fail("store badge mismatch")

    inputs = catalog["inputs"]
    names = tuple(item["name"] for item in inputs)
    if names != EXPECTED_INPUTS or len(inputs) != 9:
        fail(f"input fields mismatch: {names}")
    if tuple(snapshot["inputs"][i]["name"] for i in range(len(inputs))) != EXPECTED_INPUTS:
        fail("snapshot input fields mismatch")
    by_name = {item["name"]: item for item in inputs}
    if by_name["keyword"]["default"] != "Nike" or by_name["country"]["default"] != "US":
        fail("keyword or country default mismatch")
    if by_name["activeStatus"]["default"] != "active" or by_name["activeStatus"]["enum"] != ["active", "inactive", "all"]:
        fail("activeStatus mismatch")
    if by_name["maxVideos"]["default"] != 1 or by_name["maxVideos"]["minimum"] != 1 or by_name["maxVideos"]["maximum"] != 50:
        fail("maxVideos limits mismatch")
    if by_name["productBrief"]["default"] != "":
        fail("productBrief default mismatch")
    if by_name["geminiApiKey"]["default"] is not None:
        fail("geminiApiKey default mismatch")

    outputs = catalog["outputs"]
    if tuple(outputs["dataset_fields"]) != EXPECTED_DATASET_FIELDS or len(outputs["dataset_fields"]) != 19:
        fail("dataset fields mismatch")
    if tuple(outputs["shot_fields"]) != EXPECTED_SHOT_FIELDS or len(outputs["shot_fields"]) != 7:
        fail("shot fields mismatch")
    if tuple(outputs["script_fields"]) != EXPECTED_SCRIPT_FIELDS or len(outputs["script_fields"]) != 7:
        fail("script fields mismatch")
    if tuple(outputs["summary_fields"]) != EXPECTED_SUMMARY_FIELDS or len(outputs["summary_fields"]) != 14:
        fail("summary fields mismatch")
    if tuple(outputs["hook_types"]) != EXPECTED_HOOK_TYPES or len(outputs["hook_types"]) != 9:
        fail("hook types mismatch")
    if tuple(outputs["shot_jobs"]) != EXPECTED_SHOT_JOBS or len(outputs["shot_jobs"]) != 10:
        fail("shot jobs mismatch")
    if outputs["statuses"] != ["ok", "error", "no_results"]:
        fail("statuses mismatch")
    if outputs["source_types"] != ["meta_ad_library", "direct_url"]:
        fail("source types mismatch")
    if outputs["views"] != ["overview"] or len(outputs["overview_fields"]) != 11:
        fail("dataset views mismatch")
    if outputs["summary_record"] != "RUN_SUMMARY":
        fail("summary record mismatch")
    if len(catalog["error_codes"]) != 20:
        fail(f"error code count mismatch: {len(catalog['error_codes'])}")

    limits = catalog["limits"]
    if limits != snapshot["limits"]:
        fail("catalog limits differ from snapshot")
    expected_limits = {
        "page_ids_max": 10,
        "max_videos": {"default": 1, "min": 1, "max": 50},
        "free_tier_max_videos": 3,
        "keyword_max_chars": 200,
        "video_max_bytes": 52428800,
        "video_max_mb": 50,
        "inline_max_bytes": 18874368,
        "inline_max_mb": 18,
        "run_timeout_secs": 300,
        "actor_deadline_secs": 240,
        "default_memory_mb": 512,
        "min_memory_mb": 512,
        "meta_search_max_pages": 3,
        "download_timeout_secs": 25,
    }
    if limits != expected_limits:
        fail(f"limits mismatch: {limits}")
    if catalog["defaults"] != snapshot["defaults"]:
        fail("catalog defaults differ from snapshot")
    if catalog["defaults"]["model"] != "gemini-3.5-flash-lite":
        fail("model mismatch")

    sample = catalog["sample_run"]
    expected_sample = {
        "run_id": "paJLH2e35wccYZy4P",
        "dataset_id": "oZVZgtuewcVfMJ1wY",
        "build": "1.0.6",
        "items": 1,
        "status_ok": 1,
        "status_error": 0,
        "shots": 15,
        "duration_s": 22.25,
        "product_reveal_s": 20.25,
        "pacing_cuts_per_10s": 6.74,
        "hook_type": "visual_demo",
        "latency_s": 8.91,
        "charged": False,
        "charged_usd": 0.0,
        "estimated_llm_cost_usd": 0.004352,
        "monotonic": True,
    }
    if sample != snapshot["sample_run"]:
        fail("catalog sample_run differs from snapshot")
    for key, value in expected_sample.items():
        if sample.get(key) != value:
            fail(f"sample_run.{key} mismatch: {sample.get(key)} != {value}")
    if sample["events_charged"] != {"ad-shot-list": 0, "script-rewrite": 0, "extra-video-minute": 0}:
        fail("sample_run events_charged mismatch")

    rewrite = catalog["sample_rewrite_run"]
    expected_rewrite = {
        "run_id": "aBrfjbPcmdYalU548",
        "dataset_id": "hoBCsbFDWHI7ef3HT",
        "build": "1.0.5",
        "items": 1,
        "status_ok": 1,
        "shots": 6,
        "script_shots": 6,
        "duration_s": 5,
        "hook_type": "pattern_interrupt",
        "page_name": "Jordan",
        "latency_s": 10.53,
        "charged": False,
        "charged_usd": 0.0,
        "product_brief_provided": True,
        "estimated_llm_cost_usd": 0.003386,
        "monotonic": True,
    }
    if rewrite != snapshot["sample_rewrite_run"]:
        fail("catalog sample_rewrite_run differs from snapshot")
    for key, value in expected_rewrite.items():
        if rewrite.get(key) != value:
            fail(f"sample_rewrite_run.{key} mismatch: {rewrite.get(key)} != {value}")
    if rewrite["events_charged"] != {"ad-shot-list": 0, "script-rewrite": 0, "extra-video-minute": 0}:
        fail("sample_rewrite_run events_charged mismatch")

    return catalog, snapshot


def check_twins_content(catalog: dict) -> None:
    for rel, must in {
        "overview.md": ("r6TUxUU4amYjg62aC", "15 monotonic shots", "1.0.7"),
        "pricing.md": ("$0.04", "$0.06", "$0.60", "$4.00", "$6.00", "2026-12-22", "from $2.00 / 1,000 listings", "240"),
        "input-schema.md": tuple(f"`{n}`" for n in EXPECTED_INPUTS) + ("50 MB", "25 seconds"),
        "output-schema.md": tuple(f"`{f}`" for f in EXPECTED_DATASET_FIELDS) + tuple(f"`{f}`" for f in EXPECTED_SHOT_FIELDS) + tuple(f"`{f}`" for f in EXPECTED_SCRIPT_FIELDS) + tuple(f"`{f}`" for f in EXPECTED_SUMMARY_FIELDS),
        "hook-types.md": tuple(f"`{h}`" for h in EXPECTED_HOOK_TYPES) + ("pacing_cuts_per_10s", "product_reveal_s"),
        "pipeline-and-sources.md": ("$TMPDIR", "50 MB", "25-second", "240-second", "curl_cffi"),
        "api-and-mcp.md": ("run-sync-get-dataset-items", "mcp.apify.com", "oss-ad-video-shot-list-api", "adshot.py"),
        "sample-data.md": ("paJLH2e35wccYZy4P", "aBrfjbPcmdYalU548", "6.74", "FIT2RUN THE RUNNER'S SUPERSTORE"),
        "comparison.md": ("tubetext/video-breakdown-ai", "steadyfetch/facebook-ads-transcript-scraper", "apimy/video-breakdown-ai", "www.foreplay.co/pricing", "2026-12-08"),
        "use-cases.md": ("maxTotalChargeUsd", "productBrief", "n8n", "mcp.apify.com"),
        "data-use-and-privacy.md": ("$TMPDIR", "MIT", "Listingrail", "not affiliated"),
    }.items():
        text = (ROOT / rel).read_text(encoding="utf-8")
        for token in must:
            if token not in text:
                fail(f"{rel} missing token {token!r}")


def check_faq(catalog: dict) -> None:
    faq = catalog.get("faq", [])
    if len(faq) != EXPECTED_FAQ:
        fail(f"expected {EXPECTED_FAQ} FAQ entries, found {len(faq)}")
    faq_text = (ROOT / "faq.md").read_text(encoding="utf-8")
    questions = re.findall(r"^## (.+)$", faq_text, flags=re.M)
    if len(questions) != len(faq):
        fail(f"FAQ heading count differs from catalog: {len(questions)} != {len(faq)}")
    for item in faq:
        if item["question"] not in questions:
            fail(f"FAQ question missing from faq.md: {item['question']}")
        if not item["answer"] or len(item["answer"]) < 40:
            fail("FAQ answer too short")


def check_llms_files(catalog: dict, paths: list[str]) -> None:
    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    if not llms.startswith("# Meta Ad Video Shot-List Scraper\n"):
        fail("llms.txt H1 mismatch")
    if not llms.splitlines()[2].startswith("> "):
        fail("llms.txt blockquote summary missing")
    for token in (
        CANONICAL,
        ACTOR_ID,
        SNAPSHOT_DATE,
        "$0.04",
        "$0.02",
        "$0.01",
        "$2.00",
        "19 dataset row fields",
        "9 optional fields",
        "15 monotonic shots",
        "6 original `rewritten_script` entries",
    ):
        if token not in llms:
            fail(f"llms.txt missing token {token!r}")
    if "benthepythondev00.github.io" in llms or "github.io" in llms:
        fail("llms.txt contains a retired GitHub Pages host")
    for path in paths:
        if RAW_BASE + path not in llms:
            fail(f"llms.txt missing twin link {path}")
    for name in ("llms-full.txt", "catalog.json", "schema.json", "data/snapshot.json", "data/sample-run.json", "data/sample-rewrite-run.json", "README.md"):
        if RAW_BASE + name not in llms:
            fail(f"llms.txt missing machine-readable link {name}")
    check_urls(llms, "llms.txt")
    check_links_inside_repo(llms, "llms.txt", set(paths))

    full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
    if not full.startswith("# Meta Ad Video Shot-List Scraper: Complete Machine-Readable Reference"):
        fail("llms-full.txt header mismatch")
    for path in paths:
        body = (ROOT / path).read_text(encoding="utf-8").strip()
        if body not in full:
            fail(f"llms-full.txt missing content of {path}")
    check_urls(full, "llms-full.txt")
    check_links_inside_repo(full, "llms-full.txt", set(paths))
    if full.count("\n---\n") < EXPECTED_TWINS:
        fail("llms-full.txt separators missing")


def _is_monotonic(shots: list[dict]) -> bool:
    if not shots:
        return False
    prev = 0.0
    for shot in shots:
        start = shot["start_s"]
        end = shot["end_s"]
        if start < prev or end <= start:
            return False
        prev = end
    return True


def check_sample_runs(catalog: dict) -> None:
    sample = load_json("data/sample-run.json")
    rows = sample["items"]
    if len(rows) != 1 or sample["run_id"] != "paJLH2e35wccYZy4P" or sample["dataset_id"] != "oZVZgtuewcVfMJ1wY":
        fail("sample run identifiers mismatch")
    row = rows[0]
    if row["status"] != "ok" or row["charged"] is not False:
        fail("sample row status or charged mismatch")
    for field in EXPECTED_DATASET_FIELDS:
        if field not in row:
            fail(f"sample row missing field {field}")
    if len(row["shots"]) != 15 or not _is_monotonic(row["shots"]):
        fail("sample run shots count or monotonicity mismatch")
    for shot in row["shots"]:
        for field in EXPECTED_SHOT_FIELDS:
            if field not in shot:
                fail(f"sample shot missing field {field}")
    if row["shots"][0]["start_s"] != 0.0 or row["shots"][-1]["end_s"] != row["video_duration_s"]:
        fail("sample run shots do not span the video duration")
    if row["hook_type"] not in EXPECTED_HOOK_TYPES:
        fail("sample hook_type not in fixed list")
    if round(len(row["shots"]) / row["video_duration_s"] * 10, 2) != row["pacing_cuts_per_10s"]:
        fail("sample pacing math mismatch")
    if not 0 <= row["product_reveal_s"] <= row["video_duration_s"]:
        fail("sample product_reveal_s out of range")
    if row["rewritten_script"] is not None:
        fail("sample run without productBrief should have null rewritten_script")
    summary = sample["summary"]
    for field in EXPECTED_SUMMARY_FIELDS:
        if field not in summary:
            fail(f"sample RUN_SUMMARY missing field {field}")
    if summary["videos_analyzed"] != 1 or summary["videos_failed"] != 0 or summary["events_charged"] != {
        "ad-shot-list": 0,
        "script-rewrite": 0,
        "extra-video-minute": 0,
    }:
        fail("sample RUN_SUMMARY totals mismatch")
    if sample["input"]["keyword"] != "Nike" or sample["input"]["maxVideos"] != 1 or sample["input"]["productBrief"] != "":
        fail("sample run input mismatch")
    if sample["build"] != "1.0.6" or summary["model"] != "gemini-3.5-flash-lite":
        fail("sample run build or model mismatch")
    if abs(summary["estimated_llm_cost_usd"] - 0.004352) > 1e-9:
        fail("sample run estimated cost mismatch")
    if len(row["shots"]) != catalog["sample_run"]["shots"]:
        fail("sample run shot count differs from catalog")

    rewrite = load_json("data/sample-rewrite-run.json")
    if len(rewrite["items"]) != 1 or rewrite["run_id"] != "aBrfjbPcmdYalU548" or rewrite["dataset_id"] != "hoBCsbFDWHI7ef3HT":
        fail("rewrite sample identifiers mismatch")
    rrow = rewrite["items"][0]
    if rrow["status"] != "ok" or rrow["charged"] is not False:
        fail("rewrite sample row status or charged mismatch")
    if len(rrow["shots"]) != 6 or not _is_monotonic(rrow["shots"]):
        fail("rewrite sample shots mismatch")
    script = rrow.get("rewritten_script")
    if not isinstance(script, list) or len(script) != 6 or not _is_monotonic(script):
        fail("rewrite sample rewritten_script mismatch")
    for entry in script:
        for field in EXPECTED_SCRIPT_FIELDS:
            if field not in entry:
                fail(f"rewrite sample entry missing field {field}")
    if not rewrite["input"].get("productBrief") or not rewrite["summary"]["product_brief_provided"]:
        fail("rewrite sample brief mismatch")
    if rewrite["summary"]["events_charged"] != {"ad-shot-list": 0, "script-rewrite": 0, "extra-video-minute": 0}:
        fail("rewrite sample events_charged mismatch")
    if abs(rewrite["summary"]["estimated_llm_cost_usd"] - 0.003386) > 1e-9:
        fail("rewrite sample estimated cost mismatch")
    if rewrite["build"] != "1.0.5" or rrow["page_name"] != "Jordan":
        fail("rewrite sample build or page mismatch")


def check_schema(catalog: dict) -> None:
    schema = load_json("schema.json")
    if schema.get("@context") != "https://schema.org":
        fail("schema.json @context mismatch")
    graph = schema.get("@graph", [])
    types = {node.get("@type") for node in graph}
    if types != {"SoftwareApplication", "FAQPage"}:
        fail(f"schema.json graph types mismatch: {types}")
    app = next(node for node in graph if node.get("@type") == "SoftwareApplication")
    if app["url"] != CANONICAL or app["softwareVersion"] != BUILD or app["datePublished"] != "2026-10-21":
        fail("schema.json SoftwareApplication mismatch")
    prices = sorted(offer["price"] for offer in app["offers"])
    if prices != ["0.01", "0.02", "0.04"]:
        fail("schema.json offer prices mismatch")
    faq_node = next(node for node in graph if node.get("@type") == "FAQPage")
    if len(faq_node["mainEntity"]) != EXPECTED_FAQ:
        fail("schema.json FAQ count mismatch")
    for entry, item in zip(faq_node["mainEntity"], catalog["faq"]):
        if entry["@type"] != "Question" or entry["name"] != item["question"]:
            fail("schema.json FAQ question mismatch")
        if entry["acceptedAnswer"]["@type"] != "Answer" or entry["acceptedAnswer"]["text"] != item["answer"]:
            fail("schema.json FAQ answer mismatch")


def check_pricing_math(catalog: dict) -> None:
    events = catalog["pricing"]["scheduled"]["events"]
    shot = events["ad-shot-list"]["tier_prices_usd"]
    rewrite = events["script-rewrite"]["tier_prices_usd"]
    extra = events["extra-video-minute"]["tier_prices_usd"]
    if round(shot["FREE"], 4) != 0.04 or round(shot["FREE"] + rewrite["FREE"], 4) != 0.06:
        fail("one-video pricing math mismatch")
    if round(10 * (shot["FREE"] + rewrite["FREE"]), 4) != 0.6 or round(100 * shot["FREE"], 4) != 4.0:
        fail("batch pricing math mismatch")
    if round(100 * (shot["FREE"] + rewrite["FREE"]), 4) != 6.0:
        fail("100-video brief pricing math mismatch")
    if round(shot["FREE"] + 2 * extra["FREE"], 4) != 0.06:
        fail("240-second pricing math mismatch")
    if round(shot["GOLD"] + 2 * extra["GOLD"], 4) != 0.05:
        fail("240-second Gold pricing math mismatch")
    if round(20 * (shot["FREE"] + rewrite["FREE"]), 2) != 1.20:
        fail("20-video brief Free pricing math mismatch")
    if round(20 * (shot["SILVER"] + rewrite["SILVER"]), 2) != 1.06:
        fail("20-video brief Silver pricing math mismatch")
    if round(20 * (shot["GOLD"] + rewrite["GOLD"]), 2) != 0.90:
        fail("20-video brief Gold pricing math mismatch")
    if round(10 * (shot["SILVER"] + rewrite["SILVER"]), 2) != 0.53:
        fail("10-video brief Silver pricing math mismatch")
    if round(30 * shot["GOLD"], 4) != 0.90:
        fail("30-video Gold pricing math mismatch")
    if round(25 * (shot["GOLD"] + rewrite["GOLD"]), 3) != 1.125:
        fail("25-video brief Gold pricing math mismatch")
    pricing_text = (ROOT / "pricing.md").read_text(encoding="utf-8")
    for token in ("$0.04", "$0.06", "$0.60", "$4.00", "$6.00", "$0.53", "$0.45", "2026-12-22", "2026-12-16", "from $2.00 / 1,000 listings"):
        if token not in pricing_text:
            fail(f"pricing.md missing token {token!r}")


def check_readme_and_license() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for token in (
        CANONICAL,
        "utm_source=github&utm_medium=llms_txt&utm_campaign=ad-video-shot-list-api-llms",
        "apify call benthepythondev/ad-video-shot-list-api",
        "apify-client",
        "from apify_client import ApifyClient",
        "mcp.apify.com",
        "python3 scripts/verify.py",
        "MIT",
        "Listingrail",
        "oss-ad-video-shot-list-api",
    ):
        if token not in readme:
            fail(f"README.md missing {token!r}")
    check_urls(readme, "README.md")
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    if not license_text.startswith("MIT License") or "Listingrail" not in license_text:
        fail("LICENSE mismatch")


def main() -> int:
    check_structure()
    catalog, _snapshot = check_catalog_and_snapshot()
    paths = check_twins(catalog)
    check_twins_content(catalog)
    check_faq(catalog)
    check_llms_files(catalog, paths)
    check_sample_runs(catalog)
    check_schema(catalog)
    check_pricing_math(catalog)
    check_readme_and_license()
    # Make sure no Markdown file in the repo is orphaned from llms-full.txt.
    full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
    for path in ROOT.rglob("*.md"):
        rel = str(path.relative_to(ROOT))
        if rel == "README.md" or rel in paths:
            continue
        if path.read_text(encoding="utf-8").strip() not in full:
            fail(f"unexpected Markdown file {rel}")
    print(
        f"Validation passed: {len(paths)} twins, {len(catalog['inputs'])} inputs, "
        f"{len(catalog['outputs']['dataset_fields'])} dataset fields, {len(catalog['outputs']['shot_fields'])} shot fields, "
        f"{len(catalog['outputs']['script_fields'])} script fields, {len(catalog['outputs']['summary_fields'])} summary fields, "
        f"{len(catalog['faq'])} FAQ entries, snapshot {SNAPSHOT_DATE}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
