import json, pathlib, tempfile, unittest, tracker
ROOT = pathlib.Path(__file__).resolve().parent.parent
class TestTracker(unittest.TestCase):
    def test_sample_and_csv(self):
        rows = json.loads((ROOT / "sample_data/sample_ads.json").read_text("utf-8"))
        self.assertGreater(len(rows), 0)
        s = tracker.summarize_ads(rows); self.assertEqual(s["successful_ads"], len(rows))
        with tempfile.TemporaryDirectory() as td:
            out = pathlib.Path(td) / "ads.csv"
            self.assertEqual(tracker.export_csv(rows, out), len(rows))
            self.assertIn("advertiserName", out.read_text("utf-8"))
        self.assertIn("Competitor Ad Digest", tracker.build_slack_payload(rows)["text"])
        wf = json.loads((ROOT / "n8n/weekly-competitor-ad-alerts.json").read_text("utf-8"))
        self.assertEqual(len(wf["nodes"]), 4)
if __name__ == "__main__": unittest.main()
