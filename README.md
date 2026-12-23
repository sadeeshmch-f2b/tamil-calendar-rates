# Daily rates for the நாட்காட்டி app

`rates.json` here is what the app shows as today's gold, silver, USD and fuel prices.
A free GitHub Actions job updates it through the day, and in the morning waits for the jewellers' rate; GitHub Pages serves it.
Live copy: https://sadeeshmch-f2b.github.io/tamil-calendar-rates/rates.json

## One-time setup (about 10 minutes)

1. Create a **public** GitHub repository, e.g. `tamil-calendar-data`, and push this folder to it.
2. Repository → Settings → Pages → Source: *Deploy from a branch*, branch `main`, folder `/ (root)`.
3. Repository → Actions → enable workflows; open *update-rates* → **Run workflow** once.
4. The file is now at `https://<your-user>.github.io/tamil-calendar-data/rates.json`.
   Build the app with that URL:
   `./gradlew assembleRelease -PratesUrl=https://<your-user>.github.io/tamil-calendar-data/rates.json`
   (or put `ratesUrl=...` in `~/.gradle/gradle.properties`).

## When petrol/diesel prices change

Edit `fuel.json` (on github.com: open the file → ✏️ → change the numbers and `checked` date → Commit).
The next run publishes it. Oil companies' sites block automated reading, so this is manual;
prices change only a few times a year.

## Notes

- Gold/silver (`tn`): the Tamil Nadu jewellers' daily board rate — one rate for the whole state,
  what GRT, Lalithaa etc. show — read from LiveChennai's rate table, **excluding GST (3%) and making charges**.
  The app shows this. A sanity check rejects it if 22K is more than 10% away from IBJA.
- Gold/silver (`gold`, `silver`): IBJA national benchmark, used by the app only when the
  Tamil Nadu rate is missing. IBJA does not publish on holidays/weekends — the last rate stays.
- USD: open.er-api.com (free, updated daily) — the app shows "Rates By Exchange Rate API".
- If a source fails, the previous values are kept and an `errors` field is added.
- GitHub disables scheduled workflows in repos with no activity for 60 days; the bot's own
  commits count as activity, but if it ever stops, open Actions and re-enable it.

## panchangam/ — yearly calendar data

`panchangam/index.json` lists one file per calendar year (`2027.json`, `2028.json`, …) with a
`revision` and `sha256`. The app checks it once a day and downloads a year when its revision is
newer than the phone's copy, so a new year — or a corrected holiday list — needs no app update.
Generate with `tools/panchangam/generate.py --years 2027 2028 --publish ../../rates-data/panchangam`
in the app repo. Add each year's TN Government holiday list (usually notified in October–November)
and re-run before pushing.
