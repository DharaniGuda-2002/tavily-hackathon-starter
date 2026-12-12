# Tavily findings

Live tests run on 12 December 2026 with the `tvly` CLI, to check the plan in `ARCHITECTURE.md`. About 35 calls.

## What we learned

1. **Search returns past shelters as if they were open now.** The top Wake result for "emergency shelter" says the shelter opens "2 p.m. on Saturday, Jan. 31", with no year. That was 2026, almost a year earlier. The Durham shelter page has no date. Results from .gov sites have no `published_date`, and `time_range="week"` left only one unrelated result. This is why we have the monitor and the freshness rule.

2. **Use `search_depth="fast"` for `now` and `soon`.** These are Tavily's reported times for the generator question:

   | Depth | Time | Top result |
   |---|---|---|
   | ultra-fast | 0.07s | Red Cross generator page |
   | fast | 0.16s | "If you start to feel sick, dizzy, or weak while using a generator, get to fresh air RIGHT AWAY" |
   | basic | 0.48s | Red Cross Alaska news item |
   | advanced | 4.76s | Already over a 4-second budget |

3. **The Duke Energy outage map cannot be read.** Extract returns only "Please select your location", and `duke-energy.com/outages/current-outages` fails to fetch. `topic="news"` works instead: it found "Fallen trees cause Duke Energy outage in Raleigh, Durham" (CBS17, 7 December 2026). `news.duke-energy.com` also returns releases.

4. **NWS county alert pages extract cleanly.** `forecast.weather.gov/showsigwx.php?warnzone=…&warncounty=…` returns about 100 characters in about 4 seconds, for example "No Active Hazardous Weather Conditions". The pages do not name the county, so confirm the zone codes. Do not use `NWSRaleighLatestBriefing.pdf`: despite its name it was dated June 2026.

5. **How each site did** (scores are from domain-restricted searches):

   | Result | Sites |
   |---|---|
   | Strong (0.6 to 0.87) | ready.gov, cdc.gov, redcross.org, foodsafety.gov, dconc.gov, wake.gov, orangecountync.gov, ncdps.gov, usfa.fema.gov, readync.gov |
   | Weak | durhamnc.gov (0.17, and `map` returns nothing), chapelhillnc.gov (0.28) |
   | Watch for old pages | ncdps.gov 2018 and 2022 press releases, archive.cdc.gov |
   | Found by `map` | readyorange.org, orangecountync.gov/3736/Cold-Weather-Shelter |

6. **The same page comes back several times.** We saw http and https copies, `www.` and plain copies, `?s_cid=` tracking links and translated copies (ready.gov `/ja/` and `/tl/`, Red Cross Chinese PDFs). Normalise URLs before removing duplicates.

7. **One crawl builds the saved pages.** `crawl https://www.ready.gov/power-outages` with `instructions` and `max_depth=1` returned 8 relevant official pages from ready.gov, CDC, CPSC and Red Cross, about 2,000 characters each.

8. **Extract with `query` keeps answers short.** On ready.gov/power-outages it returned only the 1.9k characters about generators and carbon monoxide. The CLI rejects `chunks_per_source` on extract (it works on crawl). This has not been tested yet with the Python SDK.

9. **Local news needs filtering.** `topic="news"` also returned Instagram and Facebook posts, and limiting it to WRAL or ABC11 returned unrelated stories. Exclude social sites and let Claude check relevance.

10. **Spanish works.** CDC's `/es/` pages on power outages and carbon monoxide come back cleanly.

## Not tested

- `chunks_per_source` on extract with the Python SDK. Needs `TAVILY_API_KEY` in `.env`.
- The NWS zone codes for Durham (NCZ023), Wake (NCZ041) and Orange (NCZ022) are guesses. The county codes NCC063, NCC183 and NCC135 are standard.
