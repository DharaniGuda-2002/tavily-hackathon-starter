"""Live Tavily search on official sources. Source = {"url", "title", "content"}."""
from __future__ import annotations

import logging
import os
from concurrent.futures import ThreadPoolExecutor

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


def _search(query: str, domains: list[str], **kwargs) -> list[dict]:
    """One Tavily search mapped to Source dicts, best hit first. Raises on error."""
    global _client
    _client = _client or TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    resp = _client.search(query=query[:400], include_domains=domains, **kwargs)
    return [
        {"url": r["url"], "title": r.get("title", ""), "content": r.get("content", "")}
        for r in resp.get("results", [])
    ]


def _all_domains(county: str) -> list[str]:
    return NATIONAL + STATE + UTILITY + OFFICIAL_DOMAINS.get(county, [])


def quick_search(message: str, county: str) -> list[dict]:
    """One basic Tavily search on official sites. [] on timeout or any error."""
    try:
        return _search(
            f"{county} County NC power outage: {message}",
            _all_domains(county),
            search_depth="basic",
            max_results=5,
            timeout=4,
        )
    except Exception as e:  # never raise: agent.py falls back to saved pages
        log.warning("quick_search failed: %s", e)
        return []


def _safe_search(args: tuple) -> list[dict]:
    query, domains, time_range = args
    try:
        return _search(
            query, domains, search_depth="advanced", max_results=3, time_range=time_range, timeout=8
        )
    except Exception as e:  # one dead search must not sink the others
        log.warning("deep_search query failed: %s", e)
        return []


def deep_search(message: str, county: str) -> list[dict]:
    """Four parallel searches, then extract the top page of each. [] only if every search fails."""
    local = OFFICIAL_DOMAINS.get(county, [])
    queries = [
        (f"{county} County NC power outage: {message}", _all_domains(county), None),
        (f"{county} County NC warming center or emergency shelter open", local + STATE + ["redcross.org"], None),
        ("Duke Energy North Carolina power outage status and restoration", UTILITY, "month"),
        ("National Weather Service Raleigh NC current weather alerts", ["weather.gov"], "week"),
    ]
    try:
        # Create the client before the threads start: the lazy init is not thread-safe.
        global _client
        _client = _client or TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
        with ThreadPoolExecutor(len(queries)) as pool:
            hit_lists = list(pool.map(_safe_search, queries))

        # Top hit of each search first: scores are not comparable across searches.
        ordered = [hits[0] for hits in hit_lists if hits] + [h for hits in hit_lists for h in hits[1:]]
        sources = list({s["url"]: s for s in reversed(ordered)}.values())[::-1]
        if not sources:
            return []

        best = [hits[0]["url"] for hits in hit_lists if hits]
        try:
            # query + chunks keep the relevant part of a page inside agent.py's 4000-char cut.
            resp = _client.extract(urls=list(dict.fromkeys(best)), query=message, chunks_per_source=5, timeout=10)
            pages = {r["url"]: r.get("raw_content") for r in resp.get("results", [])}
            for s in sources:
                if pages.get(s["url"]):
                    s["content"], s["extracted"] = pages[s["url"]], True
        except Exception as e:  # keep the search snippets
            log.warning("deep_search extract failed: %s", e)
        return sources[:8]
    except Exception as e:
        log.warning("deep_search failed: %s", e)
        return []


if __name__ == "__main__":
    import time

    logging.basicConfig(level=logging.WARNING)
    for county in OFFICIAL_DOMAINS:
        for q in ("Is my food safe in the fridge?", "Can I run a generator in my garage?", "Where is a warming center?"):
            for fn in (quick_search, deep_search):
                t = time.time()
                hits = fn(q, county)
                n = sum(1 for h in hits if h.get("extracted"))
                print(f"{fn.__name__} | {county} | {q} | {time.time() - t:.1f}s | {len(hits)} hits, {n} extracted")
                for h in hits:
                    print("   ", "E" if h.get("extracted") else " ", h["url"])
