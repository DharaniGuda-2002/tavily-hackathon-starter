"""Offline tests for app/local_search.py. Run: uv run python -m unittest discover tests"""
import unittest
from unittest.mock import MagicMock, patch

from app import local_search


def hit(url):
    return {"url": url, "title": "t", "content": "snippet", "score": 0.9}


class LocalSearchTest(unittest.TestCase):
    def setUp(self):
        self.client = MagicMock()
        patcher = patch.object(local_search, "_client", self.client)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_quick_search_maps_results_and_limits_domains(self):
        self.client.search.return_value = {"results": [hit("https://cdc.gov/a")]}
        out = local_search.quick_search("food safe?", "Durham")
        self.assertEqual(out, [{"url": "https://cdc.gov/a", "title": "t", "content": "snippet"}])
        domains = self.client.search.call_args.kwargs["include_domains"]
        self.assertIn("durhamnc.gov", domains)
        self.assertNotIn("wake.gov", domains)

    def test_quick_search_returns_empty_on_error(self):
        self.client.search.side_effect = TimeoutError()
        self.assertEqual(local_search.quick_search("x", "Wake"), [])

    def test_deep_search_dedupes_and_merges_extract(self):
        self.client.search.return_value = {"results": [hit("https://a.gov/1"), hit("https://a.gov/2")]}
        self.client.extract.return_value = {"results": [{"url": "https://a.gov/1", "raw_content": "full page"}]}
        out = local_search.deep_search("where to stay?", "Orange")
        self.assertEqual([s["url"] for s in out], ["https://a.gov/1", "https://a.gov/2"])
        self.assertEqual(out[0]["content"], "full page")
        self.assertEqual(out[1]["content"], "snippet")
        self.assertEqual(self.client.search.call_count, 4)
        self.assertEqual(self.client.extract.call_args.kwargs["urls"], ["https://a.gov/1"])

    def test_deep_search_keeps_snippets_when_extract_fails(self):
        self.client.search.return_value = {"results": [hit("https://a.gov/1")]}
        self.client.extract.side_effect = RuntimeError()
        out = local_search.deep_search("x", "Wake")
        self.assertEqual(out[0]["content"], "snippet")

    def test_deep_search_survives_one_dead_search(self):
        self.client.search.side_effect = [RuntimeError(), {"results": [hit("https://a.gov/1")]}] + [RuntimeError()] * 2
        self.client.extract.return_value = {"results": []}
        self.assertEqual(len(local_search.deep_search("x", "Wake")), 1)

    def test_deep_search_returns_empty_when_all_searches_fail(self):
        self.client.search.side_effect = RuntimeError()
        self.assertEqual(local_search.deep_search("x", "Wake"), [])
        self.client.extract.assert_not_called()


if __name__ == "__main__":
    unittest.main()
