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
| Plan | "It may be out overnight. Where can we stay warm?" | Live search for shelters and outage updates |

## Architecture

```
Phone web page   ["Call 911" button, always visible]
      |  message + county
      v
Backend: safety rules --> danger sign? --> "Call 911 now" (shown at once)
      |
      v
Claude: how urgent?
      |-- now / soon --> quick Tavily search (saved copy if slow or down)
      '-- plan --------> deeper Tavily search (shelters, outages, alerts)
      |
      v
Claude: short, ordered steps, using only those sources
      |
      v
Check: every step has a source, or "Call 911 and follow the dispatcher"
```

The 911 warning comes from simple rules, so it does not wait for Claude or a search.

Every level uses Tavily. For `now` and `soon`, run one fast search on the official sources. If it is slow or fails, use a copy of the official pages fetched earlier with Tavily extract. For `plan`, run several searches and extract the best pages.

## Who does what

| Person | Owns | Delivers |
|---|---|---|
| 1. Interface | Web page | Text box, county picker, large step cards, 911 button, source links |
| 2. Agent | Backend and Claude | `/ask` endpoint, urgency choice and answer writing, based on `quickstart/claude.py` |
| 3. Safety | Rules and saved pages | Danger-sign list, saved copies of official outage, carbon monoxide and food-safety pages, source check |
| 4. Local info | Tavily | Quick search for `now` and `soon`; deeper search for shelters, outages and weather alerts in Durham, Wake and Orange counties |
| 5. Test and pitch | Quality and demo | Test questions with expected answers, backup recording, slides |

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
  "steps": [{ "text": "...", "source_url": "..." }]
}
```

`urgency` is `now`, `soon` or `plan`.

A second endpoint, `POST /danger`, takes `{ "message": "..." }` and quickly returns `{ "call_911": true }` or `false` from the safety rules alone. The page calls it alongside `/ask`, so the 911 banner never waits for Claude or Tavily.

## Official sources only

Limit Tavily to these with `include_domains`. Person 4 should confirm each one returns useful pages.

- National: `ready.gov`, `cdc.gov`, `redcross.org`, `weather.gov`, `usfa.fema.gov`
- State: `ncdps.gov`
- Local: `durhamnc.gov`, `dconc.gov`, `raleighnc.gov`, `wake.gov`, `chapelhillnc.gov`, `orangecountync.gov`
- Utility: `duke-energy.com`

## Rules for every answer

- One step at a time, in order
- One idea per sentence, in everyday words
- Every step has an official source link
- If no source covers it: "Call 911 and follow the dispatcher"

## Build order

1. Person 1 builds the page against a fake response.
2. Get the generator question working end to end.
3. Add the deeper "plan" search.
4. Stop adding features and rehearse.

## Demo

Run the three example questions in the table above, starting with the generator.

## Still open

- Check the idea against the full judging rubric.
- Heat and kitchen fire scenarios are extras, only if time allows.
