# Waste Stream Map, Netherlands

An interactive map of industrial sites in the Netherlands and the waste they send off-site,
classified with the EU List of Waste. Built as a learning project.

**Status:** first version, running on sample data. Real data from the EU Industrial Emissions Portal follows.

## What is in this repository

| Folder | What it holds |
| --- | --- |
| `docs/` | The web app (HTML, CSS, JavaScript). GitHub Pages publishes this folder. |
| `docs/data/` | The data files the map reads: `sites.geojson` and `waste_list.json`. |
| `data/` | Source tables: the EU List of Waste and the link from industrial activity to waste chapter. |
| `scripts/` | Python scripts that turn the raw EU data into the files in `docs/data/`. |
| `sample_input/` | Made-up input files used to test the scripts. |

## How the data flows

1. `scripts/parse_waste_list.py` turns the EU List of Waste into `data/waste_list.csv`.
2. `scripts/export_waste_list_json.py` makes `docs/data/waste_list.json` for the web page.
3. `scripts/build_sites.py` reads the EU site data and writes `docs/data/sites.geojson`.

## Sources

- EU List of Waste, Commission Decision 2000/532/EC, consolidated 1 June 2015 (EUR-Lex).
- EU Industrial Emissions Portal, European Environment Agency.
- Map tiles © OpenStreetMap contributors. Map library: Leaflet.
