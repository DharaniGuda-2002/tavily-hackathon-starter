# Starting prompts

Each person pastes their prompt into their coding agent, such as Claude Code, from the root of this repo. Read `ARCHITECTURE.md` first.

Each person owns their own files, so everyone can work at the same time without merge conflicts:

| Person | Owns |
|---|---|
| 1. Interface | `app/static/` |
| 2. Agent | `app/server.py`, `app/agent.py`, `pyproject.toml` |
| 3. Safety | `app/safety.py`, `app/saved_pages/`, `scripts/fetch_saved_pages.py` |
| 4. Local info | `app/local_search.py`, `scripts/monitor.py`, `app/status_cache/` |
| 5. Test and pitch | `tests/`, `demo/` |

All the Python code passes sources around in this shape:

```python
Source = {"url": str, "title": str, "content": str, "as_of": str | None}
```

`as_of` is the ISO time live information was last checked, or `None` for standing advice.

---

## 1. Interface

```text
Read ARCHITECTURE.md and AGENTS.md. I am person 1 and own the interface. Only create or change files in app/static/.

Build a single phone-sized web page in app/static/index.html, using plain HTML, CSS and JavaScript with no build step. It needs:
- A large red "Call 911" button that is always visible and opens tel:911.
- A county picker for Durham, Wake and Orange.
- A text box and a send button.
- The answer as large step cards, shown one at a time with a "Next" button. Each card has a short source link. If a step has an as_of time, show "Checked at 3:15 PM" on the card.
- If the response has "replay": true, show a clear banner: "Replay of the 31 January 2026 storm".
- A loading state that says "Finding official steps..."

When the user sends a message, call two endpoints at the same time:
- POST /danger with {"message": "..."}. It returns {"call_911": true|false} quickly. If true, show a full-width "Call 911 now" banner straight away, without waiting for /ask.
- POST /ask with {"message": "...", "county": "Durham"}. It returns the response described in ARCHITECTURE.md.

The backend isn't ready yet, so add a fake mode, turned on with ?fake=1 in the URL, that returns sample responses for the three demo questions in ARCHITECTURE.md, including a plan answer with as_of times. Use large text, high contrast, and nothing that needs fine tapping.
```

## 2. Agent

```text
Read ARCHITECTURE.md, AGENTS.md, .agents/skills/tavily-sdk/SKILL.md and quickstart/claude.py. I am person 2 and own the backend and the Claude calls. Only create or change app/server.py, app/agent.py and pyproject.toml.

Build a FastAPI app in app/server.py. Add fastapi and uvicorn with `uv add`. It should:
- Serve app/static/ at /.
- POST /danger: return {"call_911": safety.check_danger(message)}. No Claude call, so it stays fast.
- POST /ask: take {"message", "county"} and return {"urgency", "call_911", "replay", "steps": [{"text", "source_url", "as_of"}]}. Set replay from the DEMO_REPLAY environment variable.

In app/agent.py, using the anthropic SDK with claude-sonnet-5-5:
1. Ask Claude to classify urgency as "now", "soon" or "plan". If it is unsure, choose "now". Use structured output or a tool call so the result is always one of the three values.
2. Get sources: for now and soon, call local_search.quick_search(message, county), and if it returns nothing, call safety.saved_sources(message). For plan, call local_search.deep_search(message, county); it reads the status cache, so it is fast.
3. Ask Claude to write the steps using only those sources. Rules: one step at a time, in order, one idea per sentence, everyday words, and every step has the source_url it came from. For now, give at most three steps. Copy each source's as_of into its step. Tell Claude today's date and never to name a shelter or alert that is not in the sources.
4. Pass the steps through safety.check_steps(steps, sources) before returning them.

Other people are writing app/safety.py and app/local_search.py. Until they exist, put stubs with these exact signatures in your own code and swap them out later:
- safety.check_danger(message: str) -> bool
- safety.saved_sources(message: str) -> list[Source]
- safety.check_steps(steps: list[dict], sources: list[Source]) -> list[dict]
- local_search.quick_search(message: str, county: str) -> list[Source]
- local_search.deep_search(message: str, county: str) -> list[Source]
where Source = {"url": str, "title": str, "content": str, "as_of": str | None}.

Read keys from .env with python-dotenv and never print them. Make it run with: uv run uvicorn app.server:app --reload
```

## 3. Safety

```text
Read ARCHITECTURE.md, AGENTS.md and .agents/skills/tavily-sdk/SKILL.md, including its references on crawl and extract, and FINDINGS.md. I am person 3 and own the safety rules and the saved pages. Only create or change app/safety.py, app/saved_pages/ and scripts/fetch_saved_pages.py.

1. scripts/fetch_saved_pages.py: use TavilyClient.crawl starting at https://www.ready.gov/power-outages with max_depth=1, limit about 12, and instructions "power outage, generator, carbon monoxide, food safety, staying warm". It follows links to CDC, CPSC and Red Cross pages; keep only pages on the official sites in ARCHITECTURE.md. Add https://www.foodsafety.gov/food-safety-charts/food-safety-during-power-outage with TavilyClient.extract. Sort the pages into topics (generator and carbon monoxide, food safety, staying warm, power outage basics) and save each as a list of Source dicts {"url", "title", "content", "as_of": None} in app/saved_pages/<topic>.json. Print the URLs so I can check them by eye.

2. app/safety.py, with these exact signatures:
- check_danger(message: str) -> bool: plain keyword and pattern rules with no API calls, so it runs instantly. True for signs such as not breathing, unconscious, passed out, confused, dizzy near a generator, carbon monoxide alarm, fire, smoke, chest pain or severe bleeding. Lean towards True.
- saved_sources(message: str) -> list[Source]: pick the saved topic files that match the message by keywords, and return their sources.
- check_steps(steps: list[dict], sources: list[Source]) -> list[dict]: drop any step whose source_url isn't one of the given source URLs. If no steps are left, return [{"text": "Call 911 and follow the dispatcher.", "source_url": ""}].

Add a few quick tests at the bottom under if __name__ == "__main__", including messages that must return True from check_danger.
```

## 4. Local info

```text
Read ARCHITECTURE.md, AGENTS.md, .agents/skills/tavily-sdk/SKILL.md and its references on search and extract. I am person 4 and own the live Tavily search and the monitor. Only create or change app/local_search.py, scripts/monitor.py and app/status_cache/.

Read FINDINGS.md: it records which Tavily settings and sites were tested.

Write app/local_search.py with these exact signatures, where Source = {"url": str, "title": str, "content": str, "as_of": str | None}:

- OFFICIAL_DOMAINS: the national, state and utility sites from ARCHITECTURE.md, plus the per-county lists there.

- quick_search(message: str, county: str) -> list[Source]: one Tavily search with search_depth="fast", chunks_per_source=3, max_results=5 and include_domains set to the national, state and utility sites plus that county's sites. Give up after about 3 seconds and return [] on timeout or any error, never raise. Remove duplicates after normalising URLs (ignore http/https, "www.", query strings and trailing slashes) and drop translated copies such as /ja/, /tl/ or /zh/ paths.

- deep_search(message: str, county: str) -> list[Source]: read app/status_cache/<county>.json (or app/status_cache/replay/<county>.json when DEMO_REPLAY=1) and return its sources. If the cache is missing or more than an hour old, fall back to quick_search. Never raise.

Write scripts/monitor.py, run with: uv run python scripts/monitor.py --every 15. Read .agents/skills/tavily-monitor/SKILL.md and .agents/skills/tavily-list/SKILL.md first. Each run, for each county:
1. TavilyClient.extract, with query="shelter open warming center hours address", on that county's standing pages, and on its NWS alerts page https://forecast.weather.gov/showsigwx.php?warnzone=<zone>&warncounty=<county>. Starting pages: Orange https://orangecountync.gov/3736/Cold-Weather-Shelter; Wake https://www.wake.gov/departments-government/fire-services-emergency-management/emergency-management. Use map on each county site to find Durham's page and any better ones. Confirm the NWS zone codes (NCZ023 Durham, NCZ041 Wake and NCZ022 Orange are unconfirmed guesses; county codes NCC063, NCC183, NCC135).
2. TavilyClient.search with topic="news", time_range="day" for Duke Energy outages in that county and for newly opened shelters on the county sites. Exclude instagram.com, facebook.com, x.com and tiktok.com.
3. Ask Claude (claude-sonnet-5-5, structured output), giving it today's date, to turn the pages into shelter rows {name, address, hours, event_date, source_url} and alert or outage items. Drop anything whose event date is not confirmed as today or ongoing. Pages often give a weekday and day with no year, so treat those as old unless the page proves otherwise.
4. Save the result as Source dicts, each with as_of set to now, in app/status_cache/<county>.json. Print what changed since the last run, for example "Wake: new shelter at ...".

Also write app/status_cache/replay/<county>.json by hand from the real 31 January 2026 storm (for example https://wake.gov/news/wake-county-open-emergency-shelter-ahead-winter-storm), for the demo.

Under if __name__ == "__main__" in app/local_search.py, run quick_search on the three demo questions for each county and print each URL with how long the call took.
```

## 5. Test and pitch

```text
Read ARCHITECTURE.md and AGENTS.md. I am person 5 and own testing and the demo. Only create or change files in tests/ and demo/.

1. tests/questions.json: about 20 test questions across Durham, Wake and Orange counties. For each, give the expected urgency (now, soon or plan) and whether call_911 must be true. Include tricky ones: vague messages, typos, a danger sign hidden in a calm sentence ("power's out, the generator is in the garage and grandma is sleepy"), and questions the sources won't cover. Add plan questions where the only shelter pages are from a past storm: the answer must not name those shelters.

2. tests/run_questions.py: send each question to POST http://localhost:8000/ask and /danger, then print a table of expected against actual urgency and call_911, how long each took, and whether every step has a source_url. Plan steps that name a shelter or alert must have an as_of time. Any danger question that doesn't return call_911 true counts as a failure and is shown at the top.

3. demo/script.md: a 3-minute demo script. Open with the pitch line: "When the power goes out in Durham or Raleigh, our app tells you in seconds whether to call 911, what to do right now and where to get help nearby. Every step comes from official sources." Then run the three demo questions from ARCHITECTURE.md, starting with the generator (use DEMO_REPLAY=1 if no storm is happening, and say it is a replay), and end with how Claude and Tavily are each used.

4. demo/backup.md: a checklist for recording a backup video of the working demo, in case the venue Wi-Fi fails.
```
