# The First 5 Minutes: architecture and demo script

## Architecture

```mermaid
flowchart TD
    U["Phone web page<br/>app/static/index.html<br/>Call 911 button always visible"]
    U -- "message + county" --> D["POST /danger<br/>safety rules, no LLM"]
    U -- "message + county" --> A["POST /ask<br/>app/agent.py pipeline"]
    D -- "call_911: true" --> B["Red 'Call 911 now' banner<br/>shown at once"]
    B -.-> U

    A --> R{"Danger rule hit?"}
    R -- yes --> NOW["urgency = now"]
    R -- no --> C["Claude sonnet-5-5<br/>classify: now / soon / plan"]
    C --> NOW
    C --> SOON["soon"]
    C --> PLAN["plan"]

    NOW --> QS["Tavily quick search<br/>basic, 4 s timeout"]
    SOON --> QS
    PLAN --> DS["Tavily deep search<br/>shelters, outages, alerts"]

    QS -- "empty or error" --> SAVED["Saved official pages<br/>(Tavily extract, fetched earlier)"]
    QS --> W
    SAVED --> W
    DS --> W

    W["Claude sonnet-5-5<br/>write ordered steps from sources only<br/>max 3 (now) or 6"]
    W --> V{"Source check:<br/>each step has a source URL?"}
    V -- ok --> OUT["steps with source links"]
    V -- "none left" --> F["Call 911 and follow the dispatcher"]
    OUT --> U
    F --> U

    OFF["include_domains: ready.gov, cdc.gov, redcross.org, weather.gov,<br/>usfa.fema.gov, ncdps.gov, durhamnc.gov, dconc.gov, raleighnc.gov,<br/>wake.gov, chapelhillnc.gov, orangecountync.gov, duke-energy.com"]
    OFF -.-> QS
    OFF -.-> DS
```

Key points to say out loud:

- 911 banner comes from plain rules. It never waits for Claude or Tavily.
- Tavily is restricted to official domains.
- Claude writes only from the sources. Any step without a source is dropped.
- Any failure becomes "Call 911 and follow the dispatcher".

## Demo script (about 3 minutes)

Setup: `uv run uvicorn app.server:app --port 8000`, open `http://localhost:8000` on a phone or a phone-sized window. Keep a backup recording ready. County: Durham.

### 0:00 Hook (20 s)

> "Storm, power's out, it's dark. You have five minutes of panic. Is my family in danger, what do I do first, where do we go? The answers exist, but across ten official sites. We built one short answer that matches how urgent your situation is."

Point at the red Call 911 button: "Always there. We never replace 911."

### 0:20 Now: generator (60 s)

Type: `We're running the generator in the garage and feel dizzy`

- The black "Call 911 now" banner appears first, before any answer.
- Say: "That came from safety rules, not the AI. It cannot be slow or wrong."
- Cards arrive: get to fresh air, call 911, never run a generator in a garage. Max 3 steps.
- Tap a source link (cdc.gov): "Every step cites an official source."

### 1:20 Soon: food (40 s)

Type: `Power's out. Is my food still safe?`

- No banner. Calm tone.
- Steps: keep doors closed, fridge about 4 hours, freezer about 48 hours, discard food above 40 °F for 2 hours.
- Say: "Claude judged this as soon. One fast Tavily search on official sites."

### 2:00 Plan: shelter (40 s)

Switch county to Orange, type: `It may be out overnight. Where can we stay warm?`

- Longer step list with warming centers and outage updates.
- Say: "Plan level goes deeper: more Tavily searches for shelters, outages and weather alerts."

### 2:40 Close (20 s)

> "Three questions, three urgency levels, one rule: if there's danger, call 911 first. Live official sources through Tavily, every step cited, and a safe fallback when anything fails."

### If something breaks

- Tavily slow or down: the app falls back to saved official pages. Say so, it is a feature.
- Whole backend down: play the backup recording, or open `/?fake=1`.
- Never improvise medical advice. Point back to 911.

## Known gaps before demoing

- `app/safety.py` and `app/saved_pages/` do not exist yet. `app/agent.py` uses stubs (a keyword list and two hardcoded pages).
- `deep_search` in `app/local_search.py` is an alias of `quick_search`, so `plan` is not deeper yet.
- `app/local_search.py` is untracked in git.
