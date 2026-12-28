# Competitor Ad Library Tracker (Google Ads Transparency, Bing & Snapchat)

Track competitor ads across **Google Ads Transparency Center**, **Bing Ad Library**, and **Snapchat** (+ Meta with your token) with a runnable Python CLI, an importable **n8n** workflow, and **Claude Desktop MCP** config.

Powered by [**pegton/ad-library-monitor**](https://apify.com/pegton/ad-library-monitor) on Apify (`$0.002/ad` — errors and unchanged ads cost `$0`).

## What's Included
- `tracker.py` — Python CLI with CSV export, competitor summary stats, Slack Block Kit digest, and `--sample` offline dry-run mode.
- `n8n/weekly-competitor-ad-alerts.json` — Importable n8n workflow for weekly new-ad Slack alerts.
- `mcp/claude_desktop_config.json` — Ready-to-use Apify MCP config for Claude Desktop.
- `sample_data/sample_ads.json` & `.csv` — Verified live outputs from `pegton/ad-library-monitor`.
- `tests/test_tracker.py` — Automated pytest suite.

## Quickstart
```bash
# 1. Run offline on verified sample data
python3 tracker.py --sample --out-csv out/sample_ads.csv

# 2. Run live against any competitor domains
export APIFY_TOKEN="apify_api_..."
python3 tracker.py --advertisers otto.de zalando.de --platforms google microsoft --max-ads 25 --out-csv out/ads.csv
```

## Pricing Transparency
- Runs on [**pegton/ad-library-monitor**](https://apify.com/pegton/ad-library-monitor): **$0.002 per successfully scraped ad** ($2 / 1,000 ads).
- Failed lookups, errors, and unchanged ads in Monitor Mode cost **$0**.

## Tests
```bash
pytest -q
```
