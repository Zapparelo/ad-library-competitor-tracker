#!/usr/bin/env python3
"""Competitor Ad Library Tracker powered by pegton/ad-library-monitor on Apify."""
from __future__ import annotations
import argparse, csv, json, os, pathlib, sys, urllib.request
from collections import Counter
from typing import Any

ACTOR_ID = "pegton~ad-library-monitor"
APIFY_RUN_SYNC_URL = f"https://api.apify.com/v2/acts/{ACTOR_ID}/run-sync-get-dataset-items"
CSV_FIELDS = ["platform", "advertiserName", "matchedInput", "adId", "format", "headline", "displayUrl", "firstShown", "lastShown", "isActive", "adUrl"]

def fetch_competitor_ads(advertisers: list[str], platforms: list[str], max_ads_per_advertiser: int = 25, only_new_ads: bool = False, token: str | None = None, timeout: int = 180) -> list[dict[str, Any]]:
    api_token = token or os.environ.get("APIFY_TOKEN")
    if not api_token: raise ValueError("APIFY_TOKEN environment variable is required.")
    payload = {"advertisers": advertisers, "platforms": platforms, "maxAdsPerAdvertiser": max_ads_per_advertiser, "onlyNewAds": only_new_ads, "proxyConfiguration": {"useApifyProxy": True}}
    req = urllib.request.Request(f"{APIFY_RUN_SYNC_URL}?token={api_token}", data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp: data = json.loads(resp.read().decode("utf-8"))
    return [row for row in data if isinstance(row, dict)]

def filter_successful_ads(rows: list[dict[str, Any]]) -> list[dict[str, Any]]: return [r for r in rows if r.get("status") == "success"]

def summarize_ads(rows: list[dict[str, Any]]) -> dict[str, Any]:
    clean = filter_successful_ads(rows)
    return {
        "total_rows": len(rows),
        "successful_ads": len(clean),
        "active_ads": sum(1 for r in clean if r.get("isActive")),
        "by_platform": dict(Counter(r.get("platform") or "unknown" for r in clean)),
        "by_advertiser": dict(Counter(r.get("advertiserName") or r.get("matchedInput") or "unknown" for r in clean).most_common(10)),
        "by_format": dict(Counter(r.get("format") or "unknown" for r in clean)),
    }

def export_csv(rows: list[dict[str, Any]], out_path: pathlib.Path) -> int:
    clean = filter_successful_ads(rows)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in clean: w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in CSV_FIELDS})
    return len(clean)

def build_slack_payload(rows: list[dict[str, Any]], max_items: int = 5) -> dict[str, Any]:
    clean = filter_successful_ads(rows)
    s = summarize_ads(clean)
    lines = [f"*Competitor Ad Digest* — {s['successful_ads']} ads captured ({s['active_ads']} active)"]
    for ad in clean[:max_items]:
        lines.append(f"• [{(ad.get('platform') or '').upper()}] *{ad.get('advertiserName') or ad.get('matchedInput')}* ({ad.get('format') or 'ad'}) — {ad.get('adUrl') or ''}")
    return {"text": "\n".join(lines)}

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Track competitor ads via pegton/ad-library-monitor")
    p.add_argument("--advertisers", nargs="+", default=["otto.de", "zalando.de"])
    p.add_argument("--platforms", nargs="+", default=["google", "microsoft"])
    p.add_argument("--max-ads", type=int, default=25)
    p.add_argument("--only-new", action="store_true")
    p.add_argument("--sample", action="store_true")
    p.add_argument("--out-csv", type=pathlib.Path, default=None)
    args = p.parse_args(argv)
    rows = json.loads((pathlib.Path(__file__).parent / "sample_data/sample_ads.json").read_text("utf-8")) if args.sample else fetch_competitor_ads(args.advertisers, args.platforms, args.max_ads, args.only_new)
    print(json.dumps(summarize_ads(rows), indent=2, ensure_ascii=False))
    if args.out_csv: export_csv(rows, args.out_csv)
    return 0

if __name__ == "__main__": raise SystemExit(main())
