# Genotype and phenotype data of the rice cultivars

This folder (`rice/genopheno/`, next to `recipes/` and `ontology/`) holds all the genotype and phenotype material
used to enrich the rice cultivars of the ontology. See `../overview.md` for the project as a whole and
`../ontology/README.md` (section "Genotipo e fenotipo delle cultivar") for how the data are modelled.

**Inputs of the ontology build** (`../ontology/build_ontology.py` reads them):

| File | Content | How to update |
|---|---|---|
| `cultivar_genotype_phenotype.csv` | One row per cultivar: Ente Nazionale Risi phenotype and the genotype accession (RiceVarMap v3, Zhao 2011 or NCBI SRA) | Edit by hand, then rebuild |
| `cultivar_phenotypes_ricevarmap.csv` | RiceVarMap / Zhao 2011 phenotype measurements, one row per value | `python3 extract_cultivar_phenotypes.py`, then rebuild |
| `rice_type_phenotypes_korea.csv` | Aggregate phenotypes of rice **types** used in the Korean recipes (short-grain, glutinous): median, min, max and n over the Korean accessions of Zhao 2011 | `python3 extract_type_phenotypes_korea.py`, then rebuild |

To rebuild: `python3 ../ontology/build_ontology.py` (needs `rdflib`). The source data, download scripts and notes
are described below.

## RiceVarMap phenotype downloader

`download_qualities.py` downloads every phenotype trait ("quality") for a given
rice population from the
[RiceVarMap v3 phenotype page](https://ricevarmap.ncpgr.cn/v3/phenos/?module=phenotype)
and saves it as CSV.

RiceVarMap has no REST endpoint for phenotypes (its
[API](https://ricevarmap.ncpgr.cn/v3/api_docs/) covers variants, genes and
cultivars only). The script therefore does what the web form does: it opens a
session, submits each trait/population pair and parses the result table.

## Requirements

Python 3.8+ and nothing else: only the standard library is used.

## Usage

```bash
# List the populations available in a section
python3 download_qualities.py --list

# Download all Quality traits for a population
python3 download_qualities.py "Japonica All"
python3 download_qualities.py Aus -o aus_quality

# Keep only one study
python3 download_qualities.py "Japonica All" --study "Li et al., 2020"

python3 download_qualities.py "All" --study "Zhao et al., 2011"


# Use another section of the page
python3 download_qualities.py "F1 hybrids" --category panicle_yield
```

### Options

| Option | Description |
|---|---|
| `population` | Population name (e.g. `All`, `Indica All`, `Japonica All`, `Aus`, `F1 hybrids`) or a full analysis label such as `"Li et al., 2020 \| Japonica All \| Wuchang \| 2015"` |
| `--category` | Page section: `grain_quality` (default, "Quality"), `growth_architecture`, `panicle_yield`, `resistance` |
| `--study TEXT` | Keep only analyses whose study name contains `TEXT` |
| `--no-legacy` | Skip the Xie et al. 2015 traits |
| `--no-catalog` | Skip the newer per-study traits |
| `--list` | Print the available populations and exit |
| `-o, --out PREFIX` | Output file prefix (default: `<category>_<population>`) |
| `--delay SECONDS` | Pause between requests (default `0.5`) |

## How populations are matched

Each section of the page holds two kinds of trait:

- **Legacy traits** from Xie et al. 2015, *PNAS*. In the Quality section
  these are grain weight, spikelet length, awn length, grain length, grain
  width and grain thickness. They are available for the populations
  `All`, `Indica All`, `Japonica All` and `Aus`.
- **Catalog traits** (e.g. amylose content, protein content, taste score,
  chalkiness, whiteness). Each one comes from analyses labelled
  `Study | Population [| Location | Year]`, for example
  `Li et al., 2020 | Japonica All | Wuchang | 2015`. In the Quality section
  the populations are `All`, `Japonica All` and `F1 hybrids`.

The script downloads every legacy trait and every catalog analysis whose
population equals the name you give (or whose full label equals it).

## Output

- `<prefix>_long.csv`: one row per cultivar and measurement, with columns
  `cultivar_id, cultivar_name, subpopulation, trait, source, column, value`.
- `<prefix>_wide.csv`: one row per cultivar, one column per measurement,
  e.g. `Amylose Content (%) [Li et al., 2020 | Heihe | 2015]`.

Example: `Japonica All` in the Quality section gives 51 measurements over
782 cultivars (18,760 values); `Aus` gives the 6 legacy traits for 46 cultivars.

## Caveats

- **Cultivar IDs differ between studies** (Xie et al. use IDs like `C013`,
  Li et al. 2020 use their own). The wide file joins on `cultivar_id`, so
  cultivars from different studies rarely share a row and many cells are
  empty. Use the long file if you need to match cultivars across studies
  some other way, e.g. by name.
- The site shows only samples with a value, so cultivar counts vary by trait.
- The script reads the page's HTML, so it may break if the site's layout
  changes.
- Please keep the request delay to avoid overloading the server.

## Data files in this folder

| File | Content | How it was made |
|---|---|---|
| `grain_quality_Japonica_All_long.csv`, `_wide.csv` | All Quality traits for `Japonica All`: Xie 2015 legacy traits, Li et al. 2020 (several sites), Yano et al. 2016 | `python3 download_qualities.py "Japonica All"` |
| `grain_quality_All_long.csv`, `_wide.csv` | Quality traits for `All`, **Zhao et al. 2011 only** (10 traits, ~400 cultivars). Does *not* include Xie 2015, Wei 2021, Li 2020 "All" or Wang 2018 | `python3 download_qualities.py "All" --study "Zhao et al., 2011"` |
| `zhao_amylose.csv` | Amylose content, Zhao et al. 2011 (401 cultivars) | Saved from the web page, same format as the site's table |
| `huang_gel.csv` | Gel consistency, Huang et al. 2015 F1 hybrids (1,248 hybrids) | Saved from the web page, same format as the site's table |
| `phenotypes.xls` | Zhao et al. 2011, Supplementary Data 3: **34 traits** for 413 accessions, keyed by NSFTV ID, including *Pericarp color* and *Protein content*, which RiceVarMap does not show | Downloaded from the paper |
| `41467_2011_BFncomms1467_MOESM476_ESM.xls` | Zhao et al. 2011, Supplementary Data 1: the **accessions** (name, country of origin, coordinates, subpopulation, PCs). No phenotypes | Downloaded from the paper |
| `zhao2011_phenotypes.csv` | The two XLS files above joined on NSFTV ID: one row per accession with name, country, subpopulation and all 34 traits; `NA` becomes empty | `python3 zhao2011_to_csv.py` (needs LibreOffice to read `.xls`) |
| `Dati_riso_rev.01.enterisi.it.xlsx` | Ente Nazionale Risi (enterisi.it): milled-rice traits of the main Italian varieties. Source of the Ente Risi phenotypes in `cultivar_genotype_phenotype.csv` | Moved here from `rice/` for consistency |
| `ricevarmap_cultivar_search.csv` | RiceVarMap v3 genotype collection: hits for the names of the ontology's 28 cultivars, plus all 48 Italian accessions (retrieved 2026-11-26) | `python3 ricevarmap_cultivar_search.py` (uses the API `GET /v3/api/cultivars?q=`) |
| `cultivar_phenotypes_ricevarmap.csv` | Phenotypes of the ontology cultivars matched to an accession (Baldo and Basmati from Zhao 2011, Balilla from Xie 2015), long format, read by `../ontology/build_ontology.py` | `python3 extract_cultivar_phenotypes.py` (matches are hand-curated in `MATCHES`) |
| `3k_rg_accessions_irri.csv`, `3k_rg_accessions_caas.csv` | 3,000 Rice Genomes Project: accession lists (IRRI genebank, 2,465; China National Crop Genebank / CAAS, 533) with IRIS ID, name, country and variety group. Used to check that Carnaroli and Vialone Nano are not in the 3K | Google Sheets linked from https://iric.irri.org/projects/3000-rice-genomes-project, exported as CSV on 2026-11-26 |
| `ncbi_carnaroli_vialone_nano.csv` | Sequencing samples of Carnaroli and Vialone Nano found in NCBI SRA / BioSample (WGS, RAD-seq, QTL-seq; RNA-seq excluded), with project, run and size; `used_in_ontology` marks the one linked as genotype | NCBI E-utilities searches, 2026-11-26 |
| `ricevarmap_korean_accessions.csv` | The 78 Korean accessions of the RiceVarMap v3 genotype collection (46 temperate japonica), for choosing representative Korean cultivars later (option B, `../ontology/DECISIONI.md` 9.14) | API `GET /v3/api/cultivars?q=Korea`, 2026-11-26 |
| `phenotypes.md` | Notes on the gastronomic meaning of the Quality traits, which population each one was measured on, and a check of amylose, grain size and protein for Italian and Japanese varieties | — |

Zhao et al. 2011, *Nature Communications*:
[doi:10.1038/ncomms1467](https://doi.org/10.1038/ncomms1467).

### Notes on units and trait names

- In **Huang et al. 2015** (F1 hybrids), *Amylose Content (%)* and
  *Chalkiness Degree (%)* are stored as **fractions** (e.g. 0.21 = 21%).
- RiceVarMap's **Seed Color** (Zhao 2011) is Zhao's *Seed color*, most likely
  the hull color. The bran color is Zhao's *Pericarp color*, available only in
  `zhao2011_phenotypes.csv`.
- RiceVarMap's **Grain Width** for Zhao 2011 is Zhao's *Seed width*, i.e. the
  paddy grain with its hull. Use *Brown Rice Width* for the dehulled grain.
- In the wide files, legacy (Xie 2015) columns have no `[study]` suffix,
  e.g. `Grain Length (mm)`; catalog columns do, e.g.
  `Grain Length (mm) [Li et al., 2020 | Heihe | 2015]`.
