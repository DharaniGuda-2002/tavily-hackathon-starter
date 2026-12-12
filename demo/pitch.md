# Hackathon pitch: The First 5 Minutes

## One-line pitch

When something goes wrong at home in Durham or Raleigh, our app tells you in 10 seconds whether to call 911, what to do until responders arrive, and where to get help nearby. Every step comes from official sources.

## 45-second version

During a storm, a heat emergency, or a kitchen fire, people should not have to search across a dozen pages while someone needs help. The First 5 Minutes gives Triangle residents a short, county-aware next step. If the message contains a danger sign, fast safety rules put the 911 call first. Claude turns the situation into clear, ordered guidance. Tavily finds current guidance from approved official sources, and each step links back to where it came from. For Durham, Wake, and Orange, the goal is to connect people to local emergency management, weather alerts, utility updates, shelters, or cooling centers without guessing what is open. It is a bridge to responders and trusted local information, never a replacement for 911.

## Why Claude and Tavily

- **Claude** interprets a free-form description, selects an urgency level, and turns source passages into concise, ordered steps. It must stay within retrieved evidence.
- **Tavily** searches the allowlisted official sources and retrieves the passages Claude uses. The source link stays attached to each step so people can check it.
- **Fast safety rules** surface an immediate 911 warning independently of model or search latency. This is a safety path, not a Claude-generated diagnosis.
- **County selection** scopes nearby help and local alerts to Durham, Wake, or Orange.

## Honest demo note

The `?fake=1` browser walkthrough uses clearly labeled sample responses. It demonstrates the interface and flow, not live Tavily retrieval. Do not describe sample shelters, hours, status, or citations as live results. The connected backend still needs the safety and local-search modules plus verified live status data before the product can claim all three scenarios and current local availability end to end.
