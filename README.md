# Rice Recipe Ontology

An OWL ontology for rice recipes, rice cultivars and their phenotype and genotype data, built for a case study in computational gastronomy on rice in Italian and Korean cuisine (Sapienza University of Rome).

This repository publishes:

- **the ontology** (TBox) and the **trait vocabulary**, under CC BY 4.0;
- **the code** that downloads the source recipes and rebuilds the knowledge graph (ABox), for research use only (see [Research-use notice](#research-use-notice)).

It does **not** publish the knowledge graph itself, nor the recipes it is built from. All the recipe files used as sources were obtained by **web scraping** third-party websites. Their texts, images and collections belong to their owners and are not redistributed here.

---

## Contents

| Path | What it is | License |
|---|---|---|
| `rice.0.4.2.ttl` | Ontology (TBox + RBox), version 0.4.2: 22 classes, 27 object properties, 66 datatype properties | CC BY 4.0 |
| `rice-traits.ttl` | Trait vocabulary: 26 rice grain traits (amylose content, stickiness, grain size, …) | CC BY 4.0 |
| `build_abox.py` | Builds the knowledge graph (`rice-abox.ttl`) from the downloaded recipes and the cultivar tables | PolyForm Noncommercial 1.0.0 |
| `recipes/*/` (`*.py`) | Scrapers and filters, one folder per source | PolyForm Noncommercial 1.0.0 |
| `recipes/polite_fetch.py` | Shared HTTP client of the scrapers: honest User-Agent, `robots.txt` check, delays, stop on HTTP 429/503 | PolyForm Noncommercial 1.0.0 |
| `genopheno/*.py` | Download and extraction scripts for phenotype and genotype data | PolyForm Noncommercial 1.0.0 |
| `work_with_onto/` | OWL 2 RL materialization, example SPARQL queries, and the [knowledge graph vs. LLM comparison](#knowledge-graph-or-llm) | PolyForm Noncommercial 1.0.0 |
| `llm_prompt.md` | System prompt for an LLM that answers questions with SPARQL over the graph | CC BY 4.0 |

### Not included

| Not included | Why |
|---|---|
| `recipes/**/*.json` (the downloaded recipes) | Web-scraped from third-party sites; protected by copyright and database rights |
| `rice-abox.ttl`, `work_with_onto/rice-abox-inferred.ttl` (the knowledge graph) | Built from the scraped recipes: contains their ingredient lists, method texts, descriptions and image links |
| `genopheno/grain_quality_*.csv`, `3k_rg_accessions_*.csv`, `zhao2011_phenotypes.csv`, `phenotypes.xls`, `Dati_riso_rev.01.enterisi.it.xlsx` and the other downloaded tables | Bulk downloads from RiceVarMap, Zhao et al. 2011 and the Ente Nazionale Risi; RiceVarMap does not allow redistribution of its data in whole or in substantial part |

The hand-curated cultivar tables (`genopheno/cultivar_genotype_phenotype.csv`, `cultivar_phenotypes_ricevarmap.csv`, `rice_type_phenotypes_korea.csv`) are available on request for research purposes.

---

## Research-use notice

**The code in this repository is provided for scientific research only.** It is licensed under the [PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/): you may use, modify and share it for non-commercial purposes; commercial use is not permitted.

The scrapers download content from third-party websites. **This repository does not give you any right to that content.** Whether you may download it depends on who you are, where you are, and the terms of each site. Before running the scrapers, make sure you are allowed to:

- **In the European Union**, research organisations and cultural heritage institutions may carry out text and data mining for scientific research on content they can lawfully access, under Article 3 of [Directive (EU) 2019/790](https://eur-lex.europa.eu/eli/dir/2019/790/eng) (in Italy, [Art. 70-ter of Law 633/1941](https://brocardi.it/legge-diritto-autore/titolo-i/capo-v/sezione-i/art70ter.html)). Anyone else relies on Article 4 (Art. 70-quater in Italy), which does not apply when the site has reserved its rights, for example in its terms of use or in `robots.txt`.
- **Outside the European Union**, check the law that applies to you.
- **In every case**, read the terms of use of each site.

If you run the scrapers:

- respect `robots.txt` and keep the delays between requests. The scrapers do this through `recipes/polite_fetch.py`: they never fetch a URL that `robots.txt` disallows, wait at least the `--delay` you give (5 seconds by default, 10 for the Accademia) or the `Crawl-delay` of the site if larger, and stop when the site answers HTTP 429 or 503;
- identify yourself honestly. The scrapers refuse to run until you set `SCRAPER_CONTACT` to an email address or URL where site owners can reach you; it is sent in the `User-Agent` (`RiceOntologyResearchBot/1.0 (research use only; contact: …)`);
- do not try to get around blocks, logins or rate limits: if a site refuses automated access, do not use it (as we did with maangchi.com);
- keep the downloaded content securely, use it only for your research, and **do not redistribute it**;
- when you publish results (counts, statistics, analyses), cite the original sources.

The authors accept no liability for how the code is used. This notice is not legal advice.

---

## Sources

| Source | Content | How it was obtained | Code |
|---|---|---|---|
| [GialloZafferano](https://www.giallozafferano.it/) | Italian recipes (249 used) | Web scraping | `recipes/giallozafferano/giallozafferano_scraper.py` (recipe sitemap, keeps rice recipes). The 249 recipes used so far were selected with `extract_rice.py` from an earlier scraped collection of 6,084 recipes, not included |
| [Accademia Italiana della Cucina](https://www.accademiaitalianadellacucina.it/it/ricette) | Traditional Italian regional recipes (155 used) | Web scraping | `recipes/AccademiaItalianaDellaCucina/download_ricette.py`, then `estrai_ricette_riso.py` |
| [K-Food Archive](https://kfoodarchive.com/en/recipes?category=rice) | Korean rice recipes (24) | Web scraping | `recipes/kfoodarchive/scrape_rice_kfoodarchive.py` |
| [My Korean Kitchen](https://mykoreankitchen.com/) | Korean rice recipes (40) | Web scraping (WordPress API) | `recipes/mykoreankitchen/scrape_rice_mykoreankitchen.py` |
| [Ente Nazionale Risi](https://www.enterisi.it/) | Milled-rice traits and recommended use of Italian cultivars | Downloaded data sheet | — |
| [RiceVarMap v3](https://ricevarmap.ncpgr.cn/) | Genotype accessions; grain quality phenotypes (Xie et al. 2015) | Website search and download | `genopheno/download_qualities.py`, `ricevarmap_cultivar_search.py`, `extract_cultivar_phenotypes.py` |
| Zhao et al. 2011, *Nature Communications* 2:467, [doi:10.1038/ncomms1467](https://doi.org/10.1038/ncomms1467) | Rice Diversity Panel 1 genotypes and phenotypes | Supplementary data | `genopheno/zhao2011_to_csv.py`, `extract_type_phenotypes_korea.py` |
| [NCBI SRA](https://www.ncbi.nlm.nih.gov/sra) | Whole-genome sequencing runs of Carnaroli and Vialone Nano | Public metadata | — |

If you use data from these sources, cite them and follow their terms. RiceVarMap asks to be cited as RiceVarMap v3.0.

### Why these recipe sources

Each cuisine uses two sources of a different kind: one that records **traditional, heritage cooking** and one that shows **how people cook rice at home today**. This lets the analyses compare tradition with current practice inside each cuisine, and compare Italy with Korea on similar ground.

| | Heritage / traditional | Everyday home cooking |
|---|---|---|
| **Italy** | Accademia Italiana della Cucina | GialloZafferano |
| **Korea** | K-Food Archive | My Korean Kitchen |

- **Accademia Italiana della Cucina.** A cultural institution whose aim is to document and protect the Italian culinary tradition. Its archive collects regional recipes as they are prepared locally, and **each recipe carries its region**, which makes regional analyses of rice dishes possible (risotti of the North, arancini and sartù of the South, …). It is the reference for "what Italian rice cooking traditionally is".
- **GialloZafferano.** The most widely used Italian recipe website, so it reflects the rice dishes Italians actually look up and cook today, including modern variations. Its recipes have **structured ingredient lists with quantities**, which map directly onto the ontology's `IngredientUsage` (ingredient, quantity, unit). Being a popular site, it also publishes foreign and fusion dishes: these 79 recipes were identified by hand and kept out of the Italian dataset (see `recipes/giallozafferano/gz_not_italian.md`).
- **K-Food Archive.** An archive devoted to Korean food culture, with an English-language **rice category** dedicated to Korean rice dishes. It gives the traditional side of Korean rice cooking, and every recipe also carries its Korean name, which helps match dishes across sources.
- **My Korean Kitchen.** A long-running English-language blog of Korean home cooking written by a Korean author for cooks outside Korea, which makes it a good counterpart to GialloZafferano. Its recipes are **richly structured** (ingredient groups with quantities, steps, course, cuisine, times, servings, nutrition) and are served through the site's public WordPress API, so they can be collected reliably and with little load on the site. It replaces Maangchi, the best-known source in this space, because maangchi.com refuses automated access.

All four sources also meet the practical requirements of the project:

- **rice is a category of its own** (or can be selected reliably from ingredients), so the rice recipes can be collected without guessing;
- the recipes include **ingredient lists and methods**, not only titles, which is what the ontology models;
- the sites **allow automated access** in their `robots.txt` at the pace used by `polite_fetch.py`; sites that refuse it were not used.

---

## Rebuilding the knowledge graph

Requirements: Python 3.8+, `rdflib`; the scrapers also need `requests` and `beautifulsoup4`.

```bash
# 1. Download the recipes (read the research-use notice first)
export SCRAPER_CONTACT="https://your.university.page/"   # or your email address
cd recipes/AccademiaItalianaDellaCucina
python3 download_ricette.py -o ricette.json --delay 10
python3 estrai_ricette_riso.py ricette.json ricette_riso.json
cd ../kfoodarchive     && python3 scrape_rice_kfoodarchive.py rice_recipes_kfoodarchive.json
cd ../mykoreankitchen  && python3 scrape_rice_mykoreankitchen.py rice_recipes_mykoreankitchen.json
cd ../giallozafferano  && python3 giallozafferano_scraper.py -o ricette_riso.json   # many hours; --limit 20 to try it
cd ../..

# 2. Build the knowledge graph (writes rice-abox.ttl; needs the cultivar tables in genopheno/)
python3 build_abox.py

# 3. Optional: OWL 2 RL reasoning and queries
cd work_with_onto
python3 -m venv .venv && .venv/bin/pip install rdflib owlrl
.venv/bin/python materialize.py
.venv/bin/python carnaroli_recipes.py
```

Websites change: a scraper may need updating, and a rebuilt graph may differ from the one used in our analyses.

---

## Knowledge graph or LLM?

What does the knowledge graph answer better than a large language model? [`work_with_onto/beyondLLM.md`](work_with_onto/beyondLLM.md) explains this with six demos run on the graph ([`beyond_llm_demo.py`](work_with_onto/beyond_llm_demo.py)). Each demo is compared with the answers of three LLMs (Claude Opus, Sonnet and Haiku) that answered the same questions from their own knowledge, without tools ([`llm_baseline_answers.md`](work_with_onto/llm_baseline_answers.md); one run each, December 2026).

| Question | LLMs without the graph | Knowledge graph |
|---|---|---|
| Share of GialloZafferano rice recipes naming a cultivar | "40–60 %" | 84 % (209 of 249) |
| Rice in the Accademia's Risotto alla milanese | "riso", Carnaroli or Arborio (Vialone Nano once, as an option) | Vialone Nano |
| Stickiness of Carnaroli | "below 1 g·cm" / "5–6 g·cm" / "don't know" | no value in the data |
| Amylose of Black Venere | "15–18 %" / "18–22 %" / "22–23 %" | no value in the data |
| Amylose of Baldo | "17–19 %" / "high, 22–25 %" / "low 20s" | 17.7 % (Ente Risi) and 14.36 % (Zhao et al. 2011) |
| Genome record of Carnaroli | "I don't know" (all three) | NCBI SRA run SRR13307684 |
| Is a dish whose only rice is rice wine a rice recipe? | No (all three) | No: one rule in the ontology, applied to all 4,881 ingredient usages |

In short:
- The graph answers from the evidence it holds. It gives exact counts, every value with its source, conflicting measurements side by side, and an explicit "no value" where the data has a gap.
- The models do well on judgement (the last row) and on common knowledge. Where the data is surprising they guess wrong, and for values that do not exist in the data they produce figures that disagree with each other.
- An LLM remains the better tool for explaining mechanisms, for open-ended cooking help and for natural language. [`llm_prompt.md`](llm_prompt.md) combines the two: the LLM writes SPARQL queries and answers only from their results.

The baseline is small (three models from one vendor, one run each, scored by hand): treat it as an illustration, not a benchmark.

## Extending to other data sources

The ontology does not depend on the four recipe sites or the cultivar tables used so far. A new source is added by writing a loader that maps it onto the same classes. The schema, the queries and the reasoning stay as they are.

**A new recipe source** (for example another rice cuisine: Japanese, Spanish, Indian, or more Korean sites):
1. Write a scraper or downloader in `recipes/<source>/`, using `recipes/polite_fetch.py`, and read the [research-use notice](#research-use-notice) first.
2. Add a block to `build_recipes_abox()` in `build_abox.py` that creates a `:Dataset` and its `:Recipe` individuals. Use the existing helpers: `get_ingredient_uri()` (which classifies rice and links named cultivars), `add_usage()` and `add_step()`.
3. Rebuild. `prune_recipes_without_rice()` keeps the dataset within its scope, rice recipes only, and prints any recipe it drops.

**New cultivars or measurements** (for example more accessions from the 3,000 Rice Genomes Project, or other phenotype studies):
1. Add rows to the cultivar tables in `genopheno/`, each value with its study.
2. Add new cultivar names to `CULTIVAR_KEYWORDS` in `build_abox.py`, so that recipes naming them are linked.
3. Add new traits to `rice-traits.ttl`.

**New kinds of data** (for example food composition tables for nutrition, flavour compound databases, or links to FoodOn and Wikidata) need new classes or properties in the ontology first, then a loader.

Each new source brings its own coverage and biases (see [Why these recipe sources](#why-these-recipe-sources)), so record its provenance as a `:Dataset` or `:Study`, as the current sources do.

## Licenses

- **Ontology and trait vocabulary** (`*.ttl`, `*.owl`, `llm_prompt.md`): [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/); full text in [`LICENSE-ontology`](LICENSE-ontology). The ontology header also states it (`dcterms:license`).
- **Code** (`*.py`, `*.rq`): [PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/), research and other non-commercial use only; full text in [`LICENSE`](LICENSE).
- **Third-party content** (recipes, images, phenotype and genotype data): not included, and not covered by these licenses. It remains the property of its owners.

## Citation

> Vitaletti, A. *Rice Recipe Ontology*, version 0.4.2. Sapienza University of Rome, 2026.

## Contact

Andrea Vitaletti, Sapienza University of Rome. For questions about the data, or requests from rights holders, see the contact details on the author's university page.
