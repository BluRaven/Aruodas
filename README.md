# Aruodas: Vilnius rent value map

Backup of the data and scripts behind the dashboard https://claude.ai/artifact/3NTGDunaQtqh4bnveiYjzc

- `data/` raw scrape of Aruodas search results (2026-12-10)
- `scripts/score.py` cleans fields, fits the hedonic price model, writes `out/`
  (run: `python scripts/score.py data/raw_2026-12-10.txt out 2026-12-10`)
- `out/` datasets uploaded to the dashboard (listings, districts, grid, model, contrib, snapshot)
- `deep/` listing pages read in detail (bills, washer, coziness from photos, reserved / room-only)
- `tiles/` scripts that built the pre-downloaded base map mosaics (images live in the artifact)
- `tts/` tour narration script (Kokoro)
- `deck/` the "How the rent value scores work" slides
- `mk/gen/` design-board mockup generators

## Daily watcher (pipeline/)

- `pipeline/rules.json` every personal rule in one versioned file: filters, worth, taste, the 1-10 shortlist rating, alert gate
- `pipeline/core.py` prices a listing with the frozen model (`out/frozen.json`, written by `scripts/score.py`) and applies the rules; nothing is refitted
- `pipeline/daily.py` updates `state/ledger.json` (first seen, last seen, price history, status) and writes `state/digest_DATE.json`
  (run: `python3 pipeline/daily.py data/raw_DATE.txt DATE`; add `--full-pass` when every search page was read)
- `tests/test_pipeline.py` checks the frozen model against the fit and the coded rating against the hand ratings
- Refit weekly with `scripts/score.py`; score daily with the frozen model so scores stay comparable between days

Tiers: `stretch` = over budget but exceptional value (see rating.stretch); `shortlist` = near-perfect (8+) on 2 of 3 scores and none below the floor; `read photos` = coziness would decide; `no`; `excluded` = fails a filter.
- `pipeline/collect.js` search-page collector for the owner's Chrome tab (newest first, paced, stops at known ids or any challenge)
- `pipeline/ingest.py` turns the collector's rows into the next raw snapshot and records price changes
  (order of a manual update: collect.js -> ingest.py -> daily.py -> read the detail pages it lists into `deep/deep.json` -> daily.py again)
