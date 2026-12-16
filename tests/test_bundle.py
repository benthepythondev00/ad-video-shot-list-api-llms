#!/usr/bin/env python3
"""Offline tests for the Meta Ad Video Shot-List Scraper llms.txt bundle."""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW_BASE = "https://raw.githubusercontent.com/benthepythondev00/ad-video-shot-list-api-llms/main/"
CANONICAL = "https://apify.com/benthepythondev/ad-video-shot-list-api"


def load_json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def is_monotonic(shots: list[dict]) -> bool:
    if not shots:
        return False
    prev = 0.0
    for shot in shots:
        if shot["start_s"] < prev or shot["end_s"] <= shot["start_s"]:
            return False
        prev = shot["end_s"]
    return True


class BundleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = load_json("catalog.json")
        cls.snapshot = load_json("data/snapshot.json")
        cls.sample = load_json("data/sample-run.json")
        cls.rewrite = load_json("data/sample-rewrite-run.json")
        cls.schema = load_json("schema.json")

    def test_required_files_exist(self) -> None:
        for rel in (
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
            "scripts/verify.py",
            "tests/test_bundle.py",
        ):
            self.assertTrue((ROOT / rel).is_file(), rel)

    def test_product_facts(self) -> None:
        product = self.catalog["product"]
        self.assertEqual(product["name"], "Meta Ad Video Shot-List Scraper")
        self.assertEqual(product["store_title"], "Meta Ad Video Shot-List Scraper - Hook, Script & Brief API")
        self.assertEqual(product["actor_id"], "r6TUxUU4amYjg62aC")
        self.assertEqual(product["actor_name"], "ad-video-shot-list-api")
        self.assertEqual(product["canonical_url"], CANONICAL)
        self.assertEqual(product["markdown_url"], CANONICAL + ".md")
        self.assertEqual(product["build"], "1.0.7")
        self.assertEqual(product["build_id"], "hmIP2lDpRz3xO7i7r")
        self.assertEqual(product["categories"], ["AI", "MARKETING", "SOCIAL_MEDIA"])
        self.assertEqual(product["snapshot_date"], "2026-12-16")
        self.assertEqual(product["operator_url"], "https://listingrail.com/")
        self.assertEqual(product["stats"]["totalRuns"], 169)
        self.assertEqual(product["stats"]["totalUsers"], 1)
        self.assertEqual(product["stats"]["publicActorRunStats30Days"]["SUCCEEDED"], 29)
        self.assertEqual(product["stats"]["publicActorRunStats30Days"]["FAILED"], 0)

    def test_pricing_schedule(self) -> None:
        pricing = self.catalog["pricing"]
        self.assertEqual(pricing["model"], "PAY_PER_EVENT")
        self.assertEqual(pricing["store_badge"], "from $2.00 / 1,000 listings")
        scheduled = pricing["scheduled"]
        self.assertEqual(scheduled["effective_at"], "2026-12-22T11:50:57.000Z")
        self.assertEqual(set(scheduled["events"]), {"ad-shot-list", "script-rewrite", "extra-video-minute"})
        shot = scheduled["events"]["ad-shot-list"]["tier_prices_usd"]
        self.assertEqual(set(shot), {"FREE", "BRONZE", "SILVER", "GOLD", "PLATINUM", "DIAMOND"})
        self.assertEqual(shot["FREE"], 0.04)
        self.assertEqual(shot["BRONZE"], 0.04)
        self.assertEqual(shot["SILVER"], 0.035)
        self.assertEqual(shot["GOLD"], 0.03)
        self.assertEqual(shot["DIAMOND"], 0.03)
        rewrite = scheduled["events"]["script-rewrite"]["tier_prices_usd"]
        self.assertEqual(rewrite["FREE"], 0.02)
        self.assertEqual(rewrite["SILVER"], 0.018)
        self.assertEqual(rewrite["GOLD"], 0.015)
        extra = scheduled["events"]["extra-video-minute"]["tier_prices_usd"]
        self.assertTrue(all(value == 0.01 for value in extra.values()))
        active = pricing["active"]
        self.assertEqual(active["started_at"], "2026-12-07T12:36:56.000Z")
        self.assertEqual(set(active["events"]), {"apify-actor-start", "listing", "listing-with-details"})
        self.assertEqual(active["events"]["listing"]["tier_prices_usd"]["FREE"], 0.0025)
        self.assertEqual(active["events"]["listing-with-details"]["tier_prices_usd"]["FREE"], 0.006)

    def test_cost_examples(self) -> None:
        shot = self.catalog["pricing"]["scheduled"]["events"]["ad-shot-list"]["tier_prices_usd"]
        rewrite = self.catalog["pricing"]["scheduled"]["events"]["script-rewrite"]["tier_prices_usd"]
        extra = self.catalog["pricing"]["scheduled"]["events"]["extra-video-minute"]["tier_prices_usd"]
        self.assertAlmostEqual(shot["FREE"], 0.04, places=6)
        self.assertAlmostEqual(shot["FREE"] + rewrite["FREE"], 0.06, places=6)
        self.assertAlmostEqual(10 * (shot["FREE"] + rewrite["FREE"]), 0.60, places=6)
        self.assertAlmostEqual(100 * shot["FREE"], 4.00, places=6)
        self.assertAlmostEqual(100 * (shot["FREE"] + rewrite["FREE"]), 6.00, places=6)
        self.assertAlmostEqual(shot["FREE"] + 2 * extra["FREE"], 0.06, places=6)
        self.assertAlmostEqual(20 * (shot["FREE"] + rewrite["FREE"]), 1.20, places=6)
        self.assertAlmostEqual(20 * (shot["SILVER"] + rewrite["SILVER"]), 1.06, places=6)
        self.assertAlmostEqual(20 * (shot["GOLD"] + rewrite["GOLD"]), 0.90, places=6)
        self.assertAlmostEqual(25 * (shot["GOLD"] + rewrite["GOLD"]), 1.125, places=6)
        pricing_text = (ROOT / "pricing.md").read_text(encoding="utf-8")
        for token in ("$0.04", "$0.06", "$0.60", "$4.00", "$6.00", "$0.53", "$0.45", "2026-12-22", "2026-12-16", "from $2.00 / 1,000 listings"):
            self.assertIn(token, pricing_text)

    def test_input_fields(self) -> None:
        names = [item["name"] for item in self.catalog["inputs"]]
        self.assertEqual(
            names,
            [
                "videoUrls",
                "pageIds",
                "keyword",
                "country",
                "activeStatus",
                "maxVideos",
                "productBrief",
                "geminiApiKey",
                "proxyConfiguration",
            ],
        )
        by_name = {item["name"]: item for item in self.catalog["inputs"]}
        self.assertEqual(by_name["keyword"]["default"], "Nike")
        self.assertEqual(by_name["country"]["default"], "US")
        self.assertEqual(by_name["activeStatus"]["enum"], ["active", "inactive", "all"])
        self.assertEqual(by_name["maxVideos"]["default"], 1)
        self.assertEqual(by_name["maxVideos"]["minimum"], 1)
        self.assertEqual(by_name["maxVideos"]["maximum"], 50)
        self.assertEqual(by_name["productBrief"]["default"], "")
        self.assertIsNone(by_name["geminiApiKey"]["default"])
        input_md = (ROOT / "input-schema.md").read_text(encoding="utf-8")
        for name in names:
            self.assertIn(f"`{name}`", input_md)
        self.assertIn("`fb_cookie`", input_md)
        self.assertIn("`facebookCookie`", input_md)

    def test_output_fields(self) -> None:
        outputs = self.catalog["outputs"]
        self.assertEqual(len(outputs["dataset_fields"]), 19)
        self.assertEqual(len(outputs["shot_fields"]), 7)
        self.assertEqual(len(outputs["script_fields"]), 7)
        self.assertEqual(len(outputs["summary_fields"]), 14)
        self.assertEqual(len(outputs["hook_types"]), 9)
        self.assertEqual(len(outputs["shot_jobs"]), 10)
        self.assertEqual(outputs["statuses"], ["ok", "error", "no_results"])
        self.assertEqual(outputs["source_types"], ["meta_ad_library", "direct_url"])
        self.assertEqual(outputs["views"], ["overview"])
        self.assertEqual(len(outputs["overview_fields"]), 11)
        self.assertEqual(len(self.catalog["error_codes"]), 20)
        output_md = (ROOT / "output-schema.md").read_text(encoding="utf-8")
        for field in outputs["dataset_fields"]:
            self.assertIn(f"`{field}`", output_md)
        for field in outputs["shot_fields"]:
            self.assertIn(f"`{field}`", output_md)
        for field in outputs["script_fields"]:
            self.assertIn(f"`{field}`", output_md)
        for field in outputs["summary_fields"]:
            self.assertIn(f"`{field}`", output_md)

    def test_defaults_and_limits(self) -> None:
        limits = self.catalog["limits"]
        self.assertEqual(limits["page_ids_max"], 10)
        self.assertEqual(limits["max_videos"], {"default": 1, "min": 1, "max": 50})
        self.assertEqual(limits["free_tier_max_videos"], 3)
        self.assertEqual(limits["keyword_max_chars"], 200)
        self.assertEqual(limits["video_max_bytes"], 52428800)
        self.assertEqual(limits["video_max_mb"], 50)
        self.assertEqual(limits["inline_max_mb"], 18)
        self.assertEqual(limits["run_timeout_secs"], 300)
        self.assertEqual(limits["actor_deadline_secs"], 240)
        self.assertEqual(limits["default_memory_mb"], 512)
        self.assertEqual(limits["min_memory_mb"], 512)
        self.assertEqual(limits["meta_search_max_pages"], 3)
        self.assertEqual(limits["download_timeout_secs"], 25)
        defaults = self.catalog["defaults"]
        self.assertEqual(defaults["keyword"], "Nike")
        self.assertEqual(defaults["country"], "US")
        self.assertEqual(defaults["activeStatus"], "active")
        self.assertEqual(defaults["maxVideos"], 1)
        self.assertEqual(defaults["model"], "gemini-3.5-flash-lite")

    def test_twins_complete_and_non_thin(self) -> None:
        twins = self.catalog["docs"]["twins"]
        self.assertEqual(len(twins), 13)
        self.assertEqual(self.catalog["docs"]["twins_count"], 13)
        for item in twins:
            path = ROOT / item["path"]
            self.assertTrue(path.is_file(), item["path"])
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("# "), item["path"])
            self.assertGreaterEqual(len(text), 900, item["path"])
            self.assertEqual(item["url"], RAW_BASE + item["path"])
            for link in re.findall(re.escape(RAW_BASE) + r"([A-Za-z0-9._/\-]+)", text):
                link = link.rstrip(".")
                self.assertTrue(link in {t["path"] for t in twins} or (ROOT / link).is_file(), link)

    def test_llms_txt(self) -> None:
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        lines = llms.splitlines()
        self.assertEqual(lines[0], "# Meta Ad Video Shot-List Scraper")
        self.assertTrue(lines[2].startswith("> "))
        for item in self.catalog["docs"]["twins"]:
            self.assertIn(RAW_BASE + item["path"], llms)
        for token in (
            CANONICAL,
            "r6TUxUU4amYjg62aC",
            "2026-12-16",
            "$0.04",
            "$0.02",
            "$0.01",
            "$2.00",
        ):
            self.assertIn(token, llms)
        self.assertNotIn("benthepythondev00.github.io", llms)
        self.assertNotIn("github.io", llms)

    def test_llms_full(self) -> None:
        full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
        self.assertTrue(full.startswith("# Meta Ad Video Shot-List Scraper: Complete Machine-Readable Reference"))
        for item in self.catalog["docs"]["twins"]:
            body = (ROOT / item["path"]).read_text(encoding="utf-8").strip()
            self.assertIn(body, full)
        self.assertGreaterEqual(full.count("\n---\n"), 13)

    def test_sample_rows_reconcile(self) -> None:
        sample = self.sample
        self.assertEqual(sample["run_id"], "paJLH2e35wccYZy4P")
        self.assertEqual(sample["dataset_id"], "oZVZgtuewcVfMJ1wY")
        self.assertEqual(sample["build"], "1.0.6")
        self.assertEqual(sample["status"], "SUCCEEDED")
        row = sample["items"][0]
        self.assertEqual(row["status"], "ok")
        self.assertFalse(row["charged"])
        self.assertEqual(row["source_type"], "meta_ad_library")
        self.assertEqual(row["ad_id"], "965234616610113")
        self.assertEqual(row["page_name"], "Fit2Run, The Runner's Superstore")
        self.assertEqual(row["hook_type"], "visual_demo")
        self.assertEqual(row["video_duration_s"], 22.25)
        self.assertEqual(row["product_reveal_s"], 20.25)
        self.assertEqual(row["pacing_cuts_per_10s"], 6.74)
        self.assertEqual(row["latency_s"], 8.91)
        self.assertIsNone(row["rewritten_script"])
        self.assertEqual(len(row["shots"]), 15)
        self.assertTrue(is_monotonic(row["shots"]))
        self.assertEqual(row["shots"][0]["start_s"], 0.0)
        self.assertEqual(row["shots"][-1]["end_s"], row["video_duration_s"])
        self.assertEqual(row["shots"][0]["shot_job"], "hook")
        self.assertEqual(row["shots"][-1]["shot_job"], "cta")
        self.assertEqual(row["shots"][-1]["on_screen_text"], "FIT2RUN THE RUNNER'S SUPERSTORE")
        for shot in row["shots"]:
            for field in self.catalog["outputs"]["shot_fields"]:
                self.assertIn(field, shot)
        summary = sample["summary"]
        for field in self.catalog["outputs"]["summary_fields"]:
            self.assertIn(field, summary)
        self.assertEqual(summary["model"], "gemini-3.5-flash-lite")
        self.assertEqual(summary["videos_discovered"], 1)
        self.assertEqual(summary["videos_analyzed"], 1)
        self.assertEqual(summary["videos_failed"], 0)
        self.assertEqual(summary["events_charged"], {"ad-shot-list": 0, "script-rewrite": 0, "extra-video-minute": 0})
        self.assertAlmostEqual(summary["estimated_llm_cost_usd"], 0.004352, places=9)
        self.assertEqual(sample["input"]["keyword"], "Nike")
        self.assertEqual(sample["input"]["maxVideos"], 1)
        for field in self.catalog["outputs"]["dataset_fields"]:
            self.assertIn(field, row)
        self.assertEqual(self.catalog["sample_run"]["shots"], 15)
        self.assertEqual(self.catalog["sample_run"]["pacing_cuts_per_10s"], 6.74)
        self.assertAlmostEqual(self.catalog["sample_run"]["estimated_llm_cost_usd"], 0.004352, places=9)

    def test_rewrite_sample_reconcile(self) -> None:
        rewrite = self.rewrite
        self.assertEqual(rewrite["run_id"], "aBrfjbPcmdYalU548")
        self.assertEqual(rewrite["dataset_id"], "hoBCsbFDWHI7ef3HT")
        self.assertEqual(rewrite["build"], "1.0.5")
        row = rewrite["items"][0]
        self.assertEqual(row["status"], "ok")
        self.assertFalse(row["charged"])
        self.assertEqual(row["page_name"], "Jordan")
        self.assertEqual(row["hook_type"], "pattern_interrupt")
        self.assertEqual(row["video_duration_s"], 5)
        self.assertEqual(row["latency_s"], 10.53)
        self.assertEqual(len(row["shots"]), 6)
        self.assertEqual(len(row["rewritten_script"]), 6)
        self.assertTrue(is_monotonic(row["shots"]))
        self.assertTrue(is_monotonic(row["rewritten_script"]))
        for entry in row["rewritten_script"]:
            for field in self.catalog["outputs"]["script_fields"]:
                self.assertIn(field, entry)
        self.assertIn("Electrolyte hydration stick", rewrite["input"]["productBrief"])
        self.assertTrue(rewrite["summary"]["product_brief_provided"])
        self.assertEqual(rewrite["summary"]["events_charged"], {"ad-shot-list": 0, "script-rewrite": 0, "extra-video-minute": 0})
        self.assertAlmostEqual(rewrite["summary"]["estimated_llm_cost_usd"], 0.003386, places=9)
        self.assertEqual(self.catalog["sample_rewrite_run"]["script_shots"], 6)

    def test_schema_json(self) -> None:
        self.assertEqual(self.schema["@context"], "https://schema.org")
        types = {node["@type"] for node in self.schema["@graph"]}
        self.assertEqual(types, {"SoftwareApplication", "FAQPage"})
        app = next(node for node in self.schema["@graph"] if node["@type"] == "SoftwareApplication")
        self.assertEqual(app["url"], CANONICAL)
        self.assertEqual(app["softwareVersion"], "1.0.7")
        self.assertEqual(app["datePublished"], "2026-10-21")
        self.assertEqual(app["author"]["name"], "Listingrail")
        self.assertEqual(sorted(offer["price"] for offer in app["offers"]), ["0.01", "0.02", "0.04"])
        faq = next(node for node in self.schema["@graph"] if node["@type"] == "FAQPage")
        self.assertEqual(len(faq["mainEntity"]), 15)
        for entry in faq["mainEntity"]:
            self.assertEqual(entry["@type"], "Question")
            self.assertEqual(entry["acceptedAnswer"]["@type"], "Answer")
        faq_md = (ROOT / "faq.md").read_text(encoding="utf-8")
        for item in self.catalog["faq"]:
            self.assertIn(f"## {item['question']}", faq_md)
            self.assertIn(item["answer"], faq_md)

    def test_no_forbidden_text_or_dashes(self) -> None:
        for path in list(ROOT.rglob("*.md")) + [ROOT / "llms.txt", ROOT / "llms-full.txt"]:
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, str(path))
            self.assertNotIn("\u2013", text, str(path))
            self.assertNotIn("github.io", text, str(path))
            for phrase in ("delve", "tapestry", "it's worth noting", "game-changer", "unlock the power", "seamlessly"):
                self.assertNotIn(phrase, text.lower(), str(path))

    def test_links_only_to_expected_hosts(self) -> None:
        allowed = {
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
        for path in [ROOT / p for p in ("README.md", "llms.txt", "llms-full.txt")] + [ROOT / t["path"] for t in self.catalog["docs"]["twins"]]:
            text = path.read_text(encoding="utf-8")
            for url in re.findall(r"https?://[^\s)\]\"'<>`]+", text):
                host = url.split("//", 1)[1].split("/", 1)[0]
                self.assertIn(host, allowed, f"{path.name}: {url}")

    def test_readme_setup_and_attribution(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for token in (
            CANONICAL,
            "utm_source=github&utm_medium=llms_txt&utm_campaign=ad-video-shot-list-api-llms",
            "apify call benthepythondev/ad-video-shot-list-api",
            "from apify_client import ApifyClient",
            "mcp.apify.com",
            "python3 scripts/verify.py",
            "python3 -m unittest discover -s tests -v",
            "Listingrail",
            "oss-ad-video-shot-list-api",
            "MIT",
        ):
            self.assertIn(token, readme)
        self.assertNotIn("github.io", readme)

    def test_verify_script_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/verify.py"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertIn("Validation passed: 13 twins", result.stdout)


if __name__ == "__main__":
    unittest.main()
