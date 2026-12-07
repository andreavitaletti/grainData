# Accademia Italiana della Cucina – rice recipes

Scripts that download the recipe archive of the [Accademia Italiana della Cucina](https://www.accademiaitalianadellacucina.it/it/ricette) and select the rice recipes. For research use only: read the research-use notice in the repository README before running them.

| File | What it does |
|---|---|
| `download_ricette.py` | Downloads every recipe in the archive (name, region, category, ingredients, method, URL) to `ricette.json` |
| `estrai_ricette_riso.py` | Keeps the recipes that mention "riso" in the name, ingredients or method, and writes `ricette_riso.json` |

The downloaded files are not included in the repository: the recipes belong to the Accademia.

## Usage

```bash
export SCRAPER_CONTACT="https://your.university.page/"   # or your email address
python3 download_ricette.py -o ricette.json              # resumable: re-run to continue
python3 download_ricette.py -o ricette.json --limit 50   # smoke test
python3 estrai_ricette_riso.py ricette.json ricette_riso.json
```

`download_ricette.py` goes through `../polite_fetch.py`: it identifies itself with the contact in `SCRAPER_CONTACT`, follows `robots.txt`, waits at least 10 seconds between requests (`--delay`), and stops if the site answers HTTP 429 or 503. The full archive takes many hours. Progress is saved every 10 recipes (`--save-every`), and recipes already in the output file are skipped on a new run.

The archive's listing pages do not link to the recipe pages. For each recipe the script guesses the page address from the recipe name and, if that fails, uses the site search. Recipes it cannot find are saved with an empty method and `"url": null`, and reported as `UNRESOLVED`.

## Output

`ricette.json` and `ricette_riso.json` are JSON arrays of:

```json
{"name": "...", "region": "...", "category": "...", "ingredients": ["..."], "process": "...", "url": "..."}
```

## What happens next

`build_abox.py` reads `ricette_riso.json` (170 recipes in our download). It then:

- drops the 15 recipes that contain no rice: sauces, broths and side dishes that only mention rice;
- adds the rice missing from the ingredient list of *Risotto alla gallurese*, without changing the source file.

That leaves 155 Accademia recipes in the knowledge graph.
