"""Live Tavily search on official sources. Source = {"url", "title", "content"}."""
from __future__ import annotations

import logging
import os

from dotenv import find_dotenv, load_dotenv
from tavily import TavilyClient

load_dotenv(find_dotenv())
log = logging.getLogger(__name__)

NATIONAL = ["ready.gov", "cdc.gov", "redcross.org", "weather.gov", "usfa.fema.gov"]
STATE = ["ncdps.gov"]
UTILITY = ["duke-energy.com"]
OFFICIAL_DOMAINS = {
    "Durham": ["durhamnc.gov", "dconc.gov"],
    "Wake": ["raleighnc.gov", "wake.gov"],
    "Orange": ["chapelhillnc.gov", "orangecountync.gov"],
}

_client: TavilyClient | None = None


def quick_search(message: str, county: str) -> list[dict]:
    """One basic Tavily search on official sites. [] on timeout or any error."""
    global _client
    try:
        _client = _client or TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
        resp = _client.search(
            query=f"{county} County NC power outage: {message}"[:400],
            search_depth="basic",
            max_results=5,
            include_domains=NATIONAL + STATE + UTILITY + OFFICIAL_DOMAINS.get(county, []),
            timeout=4,
        )
        return [
            {"url": r["url"], "title": r.get("title", ""), "content": r.get("content", "")}
            for r in resp.get("results", [])
        ]
    except Exception as e:  # never raise: agent.py falls back to saved pages
        log.warning("quick_search failed: %s", e)
        return []


# shortcut: plan-level questions reuse quick_search, replace with parallel advanced searches + extract.
deep_search = quick_search


if __name__ == "__main__":
    import time

    for county in OFFICIAL_DOMAINS:
        for q in ("Is my food safe in the fridge?", "Can I run a generator in my garage?", "Where is a warming center?"):
            t = time.time()
            hits = quick_search(q, county)
            print(f"{county} | {q} | {time.time() - t:.1f}s | {len(hits)} hits")
            for h in hits:
                print("   ", h["url"])
