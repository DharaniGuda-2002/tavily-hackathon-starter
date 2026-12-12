# Three-minute demo: The First 5 Minutes

## 0:00–0:20 | Pitch

> When something goes wrong at home in Durham or Raleigh, our app tells you in 10 seconds whether to call 911, what to do until responders arrive, and where to get help nearby. Every step comes from official sources.

Open `http://localhost:8000/?fake=1`. Say: “This is a sample walkthrough, so these cards show the experience and are labeled as sample data. A live answer is built from current official sources.” Point out county selection and the always-visible Call 911 button.

## 0:20–1:05 | Generator / carbon monoxide — Durham

Click **Demo: Generator / carbon monoxide** and then **Send**.

Say: “The generator is inside and someone feels dizzy. The immediate safety check raises the 911 banner without waiting for Claude or a search. The first action is to get everyone outside to fresh air. The linked CDC source is visible on each relevant step.”

## 1:05–1:50 | Heat emergency — Wake

Click **Demo: Heat emergency** and **Send**.

Say: “Confusion or collapse in the heat is an emergency. The answer puts 911 first and gives only a few clear steps while help is on the way.” Show the urgency badge and source link.

## 1:50–2:25 | Small kitchen grease fire — Orange

Click **Demo: Kitchen grease fire** and **Send**.

Say: “For a small pan fire, the safe response is different from a room filling with smoke. Never use water on a grease fire. If it spreads or the person feels unsafe, leave and call 911.” Show that the response includes the official fire-safety source.

## 2:25–3:00 | Local help and technology

Point to **Demo: Outage and nearby help** without presenting its replay card as live availability. Say: “The county choice is how we scope local emergency management, weather alerts, utility information, and verified shelter or cooling-center updates. Claude interprets the situation and writes short steps from retrieved passages. Tavily searches and extracts those official sources, which remain linked to the guidance. Safety rules keep the 911 path immediate.”

Close: “The app helps with the first steps while help is on the way; it never replaces emergency responders.”

## Demo run-through check

- [x] Each of the four preset buttons fills the expected question and county.
- [x] Generator and heat samples raise the 911 banner; the contained grease-fire sample leaves it hidden and tells the user to call if the fire spreads.
- [x] Every sample step has a source link, and the page labels sample mode instead of claiming live search.
- [x] The local-help sample shows a replay badge and explicitly says its timestamp/status is not live.
- [x] The pitch, scenario sequence, and Claude/Tavily explanation fit the three-minute order above.
