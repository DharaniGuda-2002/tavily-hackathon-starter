# Scope check against the refined idea

Checked against `ARCHITECTURE.md`, `FINDINGS.md`, the running API contract, and the refined hackathon brief.

## Present on updated main

- FastAPI `/ask` and `/danger` routes and a phone-sized accessible page.
- Durham, Wake, and Orange county selection.
- Separate danger-rule check so a 911 banner can arrive before the answer.
- Claude urgency classification and source-constrained step writing.
- An architecture for Tavily instruction search, monitored local status, and dated shelter results.
- The earlier power-outage examples and official-domain plan.

## Still needed for the refined product to work end to end

- `app/safety.py`: real danger patterns for heat stroke, collapse, severe bleeding, smoke/fire, and carbon monoxide; safe contained-fire triage; verified fallback behavior.
- `app/local_search.py`: Tavily searches restricted to the agreed official domains, county-aware local results, URL deduplication, and safe timeout behavior.
- `scripts/monitor.py` and `app/status_cache/`: verified county shelter/cooling-center, NWS alert, and outage data with `as_of`; stale or past events must never be presented as open now.
- The refined scenario coverage: contained grease fire, heat exhaustion versus heat stroke, and storm outage/CO/food safety. Existing backend guidance is power-outage centered; these other scenarios are not implemented in its source pipeline.
- County-specific cooling-center/shelter and emergency-management sources, plus verified NWS county zone codes. `FINDINGS.md` says the zone codes are still guesses.
- End-to-end verification of every answer’s official source, status freshness, and the unverified/no-source fallback. Current embedded backend stubs are not live Tavily retrieval.
- The pitch’s 10-second response target has not been measured. The current answer endpoint allows up to 30 seconds in the UI and the agent has a 20-second Claude timeout; latency must be measured and the pitch wording adjusted if the live path misses the target.
- The demo UI now has sample cards for the refined scenarios. `?fake=1` is an interface walkthrough only; it is clearly labeled and must not be represented as live search.

## Merge path

1. Merge this frontend and pitch/demo update from its feature branch.
2. Implement the safety and local-search modules described in the architecture prompts.
3. Implement and validate the monitor/cache before claiming current shelter or cooling-center availability.
4. Run the golden API evaluations against the live backend, including missed-911, stale shelter, citation, and county cases.
5. Rehearse using live mode when credentials and current data are available; otherwise disclose sample mode.
