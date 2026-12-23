# Creative Performance Dashboard (demo)

A single-page dashboard a UA team can use in place of weekly slide decks. It answers
one question: **which creative ideas are earning installs, and what should we make next?**

**Live demo:** `https://<your-username>.github.io/<repo-name>/` (see "Publish on GitHub Pages")

> All data in this repo is **synthetic**. The live version pulls from AppsFlyer, Meta Ads and
> a Google Sheet through connectors; those are switched off here and replaced by `data/sample-db.json`.

## What it shows

| Tab | What it answers |
|---|---|
| **Top Creatives** | Live spend, installs, CPI, CTR, CVR, IPM, hook rate and week-on-week trend per creative, filterable by channel, OS, format, language. |
| **In-house Creatives** | Tag analysis of creatives made in-house. A creative matrix (IPM across, spend up), attribute performance per tag, recommended tag combinations to test next (with an AI hypothesis), producer comparison, and a "not live yet" list. |
| **Creative Test Winners** | Weekly creative-test batches graded Home run / Winner / Tier 2 / Tier 3 against CTR, IPM and CPI benchmarks, with a control creative per test. |

IPM = installs per 1,000 impressions = CTR x CVR / 10. It is the winning metric because it
folds click-through and conversion into one number.

## Run it locally

No build step and no dependencies. The page loads `data/sample-db.json`, so serve the folder:

```bash
cd creative-dashboard-showcase
python3 -m http.server 8000
# open http://localhost:8000
```

## Publish on GitHub Pages

```bash
git init
git add .
git commit -m "Creative dashboard demo"
git branch -M main
git remote add origin git@github.com:<your-username>/<repo-name>.git
git push -u origin main
```

Then on GitHub: **Settings > Pages > Build and deployment > Deploy from a branch > main / (root)**.
The demo appears at `https://<your-username>.github.io/<repo-name>/` after a minute.

## How the demo works

```
index.html              the dashboard (one file: HTML, CSS and JS)
demo/claude-shim.js     stands in for the Claude artifact runtime: serves the sample "database",
                        turns the connectors off, fakes the AI hypothesis call with a template
demo/demo.css           the "Demo mode" banner
data/sample-db.json     synthetic snapshots for the three tabs + settings
scripts/generate_sample_data.py   regenerates the sample data (seeded, so reproducible)
scripts/build_demo.py             builds index.html from the private dashboard source (needs private-raw/scrub.json)
private-raw/            git-ignored; where the real raw export lives
```

The real dashboard keeps the last refresh of each tab as a shared snapshot in its own store, so
people without connector access still see the data. The demo reuses that mechanism: the shim
returns `sample-db.json` where the real page would read its store. That means the dashboard code
is unchanged between live and demo.

## Regenerate the sample data

```bash
python3 scripts/generate_sample_data.py
```

Creative names, producers, tags, spend and installs are invented. A few tags carry a hidden IPM
boost (for example 3D, mini games, cliffhangers) so the matrix and tag tables have something to find.
One creative has deliberately broken tracking (installs above clicks) to show the CVR > 100% flag.

## Keeping the real data

The real raw data never goes in this repo.

1. In the live dashboard press **Export raw data** (left sidebar). It saves one JSON file with every shared
   snapshot (Top Creatives, Share, In-house, Test Winners) and the shared settings.
2. Save it into `private-raw/` and back it up somewhere private.
3. To rebuild the demo page from the live source: `python3 scripts/build_demo.py /path/to/private/dashboard.html`.
   The build replaces account IDs, the sheet ID and branding using `private-raw/scrub.json` (git-ignored, so the real names never appear in the public script), and fails if a forbidden word survives.

## Limits of the demo

- The Share-of-spend chart and the preview play buttons are empty (they need live data or creative URLs).
- Refresh buttons are disabled; nothing is fetched from any ad platform.
- AI hypotheses in the recommendations section are canned text, not model output.
- Dates are fixed to a December 2026 snapshot.
