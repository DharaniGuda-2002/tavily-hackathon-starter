# The First 5 Minutes: what to do while help is on the way

Track 3, Ready for Anything. For people at home in the Triangle during a winter storm power outage.

## Problem

When a storm knocks out power, people in the Triangle have to work out fast whether they are in danger, what to do now and where to get help. That information is spread across many sites.

**How might we give a short, coherent answer that matches how urgent the situation is?**

The app never replaces 911. When there is a danger sign, it says to call 911 first.

## Urgency levels

| Level | Example | Response |
|---|---|---|
| Now | "We're running the generator in the garage and feel dizzy" | Get to fresh air and call 911 |
| Soon | "Power's out. Is my food still safe?" | Short official food-safety steps |
| Plan | "It may be out overnight. Where can we stay warm?" | Shelters, outages and alerts that are open or active today |

## Architecture

```
Phone web page   ["Call 911" button, always visible]
      |  message + county
      v
Backend: safety rules --> danger sign? --> "Call 911 now" (shown at once)
      |
      v
Claude: how urgent?
      |-- now / soon --> fast Tavily search (saved copy if slow or down)
      '-- plan --------> status cache (kept fresh by the monitor below)
      |
      v
Claude: short, ordered steps, using only those sources
      |
      v
Check: every step has a source, or "Call 911 and follow the dispatcher"

Monitor (every 15 min, separate process)
  extract standing county shelter pages + NWS county alert pages
  + Duke Energy news search --> Claude keeps only what is current
  --> app/status_cache/<county>.json, each item with "as_of"
```

The 911 warning comes from simple rules, so it does not wait for Claude or a search.

Every level uses Tavily, in three ways:

- **Instructions** (`now`, `soon`): one `search_depth="fast"` search on the official sources (about 0.2s). If it fails, use the saved pages, built with Tavily `crawl`.
- **Status** (`plan`): a monitor (the `tavily-monitor` skill) extracts known county pages, so `plan` answers come from a cache and are instant.
- **Shelters**: the monitor turns those pages into rows (the `tavily-list` skill): name, address, hours, event date and source.

See `FINDINGS.md` for the live API tests behind these choices.

## Who does what

| Person | Owns | Delivers |
|---|---|---|
| 1. Interface | Web page | Text box, county picker, large step cards, 911 button, source links, "checked at" times, replay label |
| 2. Agent | Backend and Claude | `/ask` endpoint, urgency choice and answer writing, based on `quickstart/claude.py` |
| 3. Safety | Rules and saved pages | Danger-sign list, saved official pages built with Tavily crawl, source check |
| 4. Local info | Tavily | Fast search for `now` and `soon`; the monitor, status cache and shelter rows for Durham, Wake and Orange counties |
| 5. Test and pitch | Quality and demo | Test questions with expected answers, stale-shelter tests, backup recording, slides |

## Shared contract

Agree on this first so everyone can work at once.

Request:

```json
{ "message": "Power is out. Is my food still safe?", "county": "Durham" }
```

`county` is `Durham`, `Wake` or `Orange`.

Response:

```json
{
  "urgency": "soon",
  "call_911": false,
  "replay": false,
  "steps": [{ "text": "...", "source_url": "...", "as_of": null }]
}
```

`urgency` is `now`, `soon` or `plan`. `as_of` is when live information (shelters, alerts, outages) was last checked, as an ISO time; it is `null` for standing advice. `replay` is `true` when the server is showing a recorded storm (see Demo).

A second endpoint, `POST /danger`, takes `{ "message": "..." }` and quickly returns `{ "call_911": true }` or `false` from the safety rules alone. The page calls it alongside `/ask`, so the 911 banner never waits for Claude or Tavily.

## Official sources only

Limit Tavily to these with `include_domains`. Each one was tested; see `FINDINGS.md`.

- National: `ready.gov`, `cdc.gov`, `redcross.org`, `weather.gov`, `usfa.fema.gov`, `foodsafety.gov`
- State: `ncdps.gov`, `readync.gov`
- Durham: `dconc.gov` (strongest), `durhamnc.gov`
- Wake: `wake.gov`, `raleighnc.gov`
- Orange: `orangecountync.gov`, `readyorange.org`, `chapelhillnc.gov`
- Utility: `duke-energy.com` (useful results come from `news.duke-energy.com`; the outage map cannot be read)

## Rules for every answer

- One step at a time, in order
- One idea per sentence, in everyday words
- Every step has an official source link
- If no source covers it: "Call 911 and follow the dispatcher"
- **Never send someone to a shelter that is not confirmed open today.** County pages often show past storms without a year (for example "Saturday, Jan. 31"). Only items the monitor confirmed as current reach the answer, and the page shows when each was checked.

## Build order

1. Person 1 builds the page against a fake response.
2. Get the generator question working end to end.
3. Run the monitor and serve `plan` answers from the status cache.
4. Stop adding features and rehearse.

## Demo

Run the three example questions in the table above, starting with the generator.

On a calm day nothing is open, so the honest `plan` answer is "no shelters open right now". For the demo, start the server with `DEMO_REPLAY=1` to serve a recorded cache from the real 31 January 2026 storm, labelled as a replay on screen.

## Still open

- Check the idea against the full judging rubric.
- Confirm the NWS zone codes for each county (see `FINDINGS.md`).
- Spanish answers: CDC Spanish pages search well. Extra, only if time allows.
- Heat and kitchen fire scenarios are extras, only if time allows.
