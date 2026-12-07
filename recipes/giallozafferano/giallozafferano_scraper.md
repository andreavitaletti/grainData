# GialloZafferano recipe scraper

`giallozafferano_scraper.py` downloads rice recipes from `ricette.giallozafferano.it` for research use. Read the research-use notice in the repository README before running it.

## How it works

1. **Recipe URLs** come from the recipe sitemap that GialloZafferano declares in its `robots.txt` (`https://ricette.giallozafferano.it/sitemap/ricette.xml`; sitemap indexes are followed), or from a text file with one URL per line (`--urls`).
2. **Each page** is parsed from its schema.org `Recipe` JSON-LD block (title, category, servings, times, steps). Ingredient and quantity pairs come from the page's ingredient list markup (`.gz-list-ingredients .gz-ingredient`: the quantity is the nested `<span>`, the name is the remaining text), because JSON-LD gives each ingredient as one free-text string. If JSON-LD has no steps, they are read from `.gz-content-recipe-step p`.
3. **Only rice recipes are kept**, with the rule of `extract_rice.py` (at least one rice-grain ingredient; rice flour or rice vinegar alone do not count). `--all` keeps every recipe.

All requests go through `../polite_fetch.py`: honest User-Agent with the contact in `SCRAPER_CONTACT`, `robots.txt` rules (longest match wins, as in RFC 9309), at least `--delay` seconds between requests (5 by default, or the site's `Crawl-delay` if larger), and a stop on HTTP 429 or 503.

## Usage

```bash
export SCRAPER_CONTACT="https://your.university.page/"    # or your email address
python3 giallozafferano_scraper.py -o ricette_riso_scaricate.json --limit 20   # smoke test: 20 pages
python3 giallozafferano_scraper.py -o ricette_riso_scaricate.json              # full run, resumable
python3 giallozafferano_scraper.py --url-filter "ris[oi]|arancin|suppl" -o ricette_riso_scaricate.json
```

- A full run reads every recipe page in the sitemap: several thousand pages at 5 seconds each, so many hours. It can be stopped and restarted: pages already read are listed in `<output>.done` and skipped.
- `--url-filter` fetches only URLs matching a regular expression. It is much faster, but misses rice recipes whose name does not mention rice (Sartù, supplì unless matched, …).

## Output

A JSON array in the format read by `build_abox.py`:

| Field | Content |
|---|---|
| `title` | recipe title |
| `url` | page URL (recorded as `:sourceURL` by `build_abox.py`) |
| `source_id` | page name in the URL, e.g. `Risotto-alla-milanese` |
| `category`, `servings`, `prep_time`, `cook_time`, `total_time` | from JSON-LD (times in ISO 8601, e.g. `PT15M`) |
| `ingredients` | list of `{"ingredient": ..., "quantity": ...}`; `quantity` is `""` when the page gives none |
| `preparation` | the steps joined into one text |

`recipeCuisine` is not set on GialloZafferano pages, so it is not extracted.

## Differences from the dataset used so far

`ricette_riso.json` (249 recipes) was selected with `extract_rice.py` from an earlier scraped collection of 6,084 GialloZafferano recipes. That collection used numeric `source_id`s and had no page URLs. A new download uses page names as `source_id`, so the recipe IRIs in the graph change, and the 79 non-Italian recipes listed in `gz_not_italian.md` must be matched again by title. The site also changes over time, so a new download will not contain exactly the same recipes.

## Tests

The parser and the download loop were tested offline, on a local server serving pages with the same structure (JSON-LD inside `@graph`, `.gz-ingredient` markup), a sitemap index, a page disallowed by `robots.txt`, a missing page, and non-rice recipes. The output was then built into the graph with `build_abox.py`. Run a short live check yourself with `--limit` before a full download.

## Note on GialloZafferano's robots.txt

The site allows general crawling (`User-agent: *`), but explicitly blocks many AI crawlers (for example `GPTBot`, `ClaudeBot`, `CCBot`, `Google-Extended`). This signals that the publisher reserves its content against AI uses. Research organisations in the EU may still mine it for scientific research under Art. 3 of Directive (EU) 2019/790; do not use the downloaded content to train AI models, and do not redistribute it.
