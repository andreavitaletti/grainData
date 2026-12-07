# GialloZafferano – rice recipes

| File | Content |
|---|---|
| `giallozafferano_scraper.py` | Downloads the rice recipes from ricette.giallozafferano.it (recipe sitemap, `robots.txt` respected, slow pace); instructions in `giallozafferano_scraper.md` |
| `extract_rice.py` | Selects from a GialloZafferano dataset the recipes with at least one rice-grain ingredient (derivatives such as rice flour or rice vinegar excluded) |
| `ricette_riso_originale.json` | Original output of the selection: 328 recipes |
| `ricette_riso.json` | Italian recipes: 249 (the original 328 minus the 79 non-Italian ones) |
| `ricette_riso_non_italiane.json` | The 79 recipes that are not really Italian, moved out of `ricette_riso.json` |
| `gz_not_italian.md` | The 79 recipes with the reason for each, by `source_id` |

The three JSON files were obtained by web scraping and are not included in the repository: the recipes belong to GialloZafferano.

Each recipe has the fields `title`, `ingredients` (a list of `{ingredient, quantity}`), `preparation` and `source_id`.

## Separating the non-Italian recipes (2026-12-03)

Some GialloZafferano rice recipes are not really Italian. They were identified by hand, from title and ingredients, and split into three levels (details in `gz_not_italian.md`):

| Level | Recipes | Examples |
|---|---|---|
| Dishes of foreign origin | 40 | sushi (14), paella (5), poke (5), zongzi, Cantonese rice, nasi goreng, biryani, dal, dolmades, chicken yassa, gallo pinto, jambalaya, lomo saltado |
| Fusion / foreign inspiration | 29 | curry with basmati rice, stir-fried rice with soy sauce, bowls, "Italian-style sushi", dishes with pilaf rice |
| Borderline cases | 10 | risottos with Sbrinz or Tête de Moine, rice with tofu, desserts with puffed rice |

All 79 were moved to `ricette_riso_non_italiane.json`, so `ricette_riso.json` contains 249. The two files together match the 328 recipes of `ricette_riso_originale.json` (same `source_id`s). The format and order of the recipes are unchanged.

`ricette_riso.json` keeps the Italian regional recipes with unusual names or ingredients (Ravioli ris e coi, rice canederli, Paniscia, Sartù) and the Italian risottos with a single exotic ingredient (turmeric, liquorice, Sichuan pepper).

Note: the `idx` column of `gz_not_italian.md` refers to the position in the original file (328 recipes).

**Effect on the knowledge graph:** `build_abox.py` reads `ricette_riso.json`, and adds `ricette_riso_non_italiane.json` only with `--include-non-italian`. The graph and the statistics in `summary.md` are built on the 249 Italian recipes (468 recipes in all, with the other sources).
