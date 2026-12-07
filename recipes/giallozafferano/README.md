# GialloZafferano – ricette a base di riso

| File | Contenuto |
|---|---|
| `giallozafferano_scraper.py` | Scarica le ricette di riso da ricette.giallozafferano.it (sitemap delle ricette, `robots.txt` rispettato, ritmo lento); istruzioni in `giallozafferano_scraper.md` |
| `extract_rice.py` | Estrae dal dataset GialloZafferano le ricette con almeno un ingrediente "riso" in chicchi (esclusi derivati come farina o aceto di riso) |
| `ricette_riso_originale.json` | Output originale dell'estrazione: 328 ricette |
| `ricette_riso.json` | Ricette italiane: 249 (le 328 originali meno le 79 non italiane) |
| `ricette_riso_non_italiane.json` | Le 79 ricette non propriamente italiane, tolte da `ricette_riso.json` |
| `gz_not_italian.md` | Elenco motivato delle 79 ricette, con `source_id` |

Ogni ricetta ha i campi `title`, `ingredients` (lista di `{ingredient, quantity}`), `preparation` e `source_id`.

## Separazione delle ricette non italiane (2026-12-03)

Alcune ricette di GialloZafferano a base di riso non sono propriamente italiane. Sono state individuate a mano, da titolo e
ingredienti, e divise in tre livelli (dettagli in `gz_not_italian.md`):

| Livello | Ricette | Esempi |
|---|---|---|
| Piatti di origine straniera | 40 | sushi (14), paella (5), poke (5), zongzi, riso alla cantonese, nasi goreng, biryani, dal, dolmades, pollo yassa, gallo pinto, jambalaya, lomo saltado |
| Fusion / ispirazione straniera | 29 | curry con riso basmati, riso saltato con salsa di soia, bowl, "Sushi all'italiana", piatti con riso pilaf |
| Casi dubbi | 10 | risotti con Sbrinz o Tête de Moine, riso con tofu, dolci con riso soffiato |

Tutte e 79 sono state spostate in `ricette_riso_non_italiane.json`, quindi `ricette_riso.json` ne contiene 249.
L'unione dei due file coincide con le 328 ricette di `ricette_riso_originale.json` (stessi `source_id`). Il formato e
l'ordine delle ricette sono quelli originali.

Restano in `ricette_riso.json` le ricette regionali italiane con nomi o ingredienti insoliti (Ravioli ris e coi,
Canederli di riso, Paniscia, Sartù) e i risotti italiani con un solo ingrediente esotico (curcuma, liquirizia, pepe
di Sichuan).

Nota: la colonna `idx` di `gz_not_italian.md` si riferisce alla posizione nel file originale (328 ricette).

**Impatto sull'ontologia:** `ontology/build_ontology.py` legge `ricette_riso.json`. Il 2026-12-03 l'ontologia, le
basi di conoscenza e le statistiche di `ontology/README.md` sono state rigenerate sulle 249 ricette italiane
(483 ricette in tutto con le altre fonti). Dettagli in `ontology/DECISIONI.md`, sezione 13.
