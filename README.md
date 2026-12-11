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
