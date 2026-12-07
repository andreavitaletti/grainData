# Example: amylose content and stickiness of the rice varieties

This example shows how to get two cooking-related traits, **amylose content** and **stickiness**, for every rice variety (cultivar) in the Rice Recipe Knowledge Graph, together with the source of each value.

## Why these two traits

- **Amylose content (%)** is the main genetic driver of cooked-grain texture. The lower the amylose, the softer and stickier the grains; the higher, the firmer and more separate. Usual classes: waxy (~0–5%), very low (~5–12%), low (~12–20%), intermediate (~20–25%), high (>25%).
- **Stickiness (g·cm)** is an instrumental measurement of how much the cooked grains stick together.

The two traits are related: in the table below, the waxy varieties (Castelmochi, CRW3) have almost no amylose and are the stickiest, while the high-amylose varieties (Thaibonnet, CRLB1, Gladio) are the least sticky. Both describe the **grain**, not the dish: the creaminess of a risotto, for example, comes mostly from the cooking technique (see `../genopheno/phenotypes.md`).

## How the data is modelled

A variety's measurements are not stored directly on the variety. Each value is a `:TraitObservation` that links to the variety's `:Phenotype`, the measured `:Trait`, a unit and the `:Study` it comes from:

```
:Variety ──:hasPhenotype──▶ :Phenotype ◀──:isObservationOfPhenotype── :TraitObservation
                                                                          │ :observesTrait ──▶ :AmyloseContent / :Stickiness
                                                                          │ :numericValue  ──▶ 19.6
                                                                          │ :hasObservationUnit ──▶ :Unit ("percent", "g*cm")
                                                                          └ :fromStudy ──▶ :Study (:studyLabel, :studyURI)
```

This structure lets the same trait of the same variety have several values from different studies (as for Baldo below), each with its own provenance, instead of a single unsourced number.

## The SPARQL query

Saved as [`amylose_stickiness.rq`](amylose_stickiness.rq). It works on the plain ABox, without a reasoner.

```sparql
PREFIX :     <http://example.com/rice#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

# Amylose content and stickiness for every rice variety (cultivar),
# one row per variety / trait / study. Works without a reasoner.
SELECT ?variety ?trait ?value ?unit ?study ?ref WHERE {
  ?v a :Variety ;
     rdfs:label ?variety ;
     :hasPhenotype ?ph .
  FILTER(langMatches(lang(?variety), "en"))          # varieties also have an @it label ("Riso Arborio")
  VALUES ?t { :AmyloseContent :Stickiness }
  ?obs :isObservationOfPhenotype ?ph ;
       :observesTrait ?t ;
       :numericValue ?value .
  BIND(STRAFTER(STR(?t), "#") AS ?trait)
  OPTIONAL { ?obs :hasObservationUnit ?u .
             ?u rdfs:label ?unit
             FILTER(langMatches(lang(?unit), "en") || lang(?unit) = "") }
  OPTIONAL { ?obs :fromStudy ?st .
             ?st :studyLabel ?study .
             OPTIONAL { ?st :studyURI ?ref } }
}
ORDER BY ?variety ?trait ?study
```

Notes on the query:

- **`VALUES ?t { … }`** restricts the observations to the two traits; add more trait IRIs (e.g. `:GrainLength`, `:ProteinContent`) to extend the table.
- **Language filters.** Varieties have an English and an Italian label ("Arborio", "Riso Arborio"); keeping only `@en` avoids duplicate rows. The `g*cm` unit has an untagged label, so the unit filter also accepts labels with no language.
- **`OPTIONAL`** for unit and study keeps a value even if its unit or provenance were missing.
- The query returns **one row per variety, trait and study** (41 rows). The table below pivots them into one row per variety.

Run it from this folder:

```bash
.venv/bin/python -c "import rdflib; g = rdflib.Graph(); g.parse('../rice-abox.ttl'); [print(*r, sep=' | ') for r in g.query(open('amylose_stickiness.rq').read())]"
```

## Result

| Variety | Amylose (%) | Ref. | Stickiness (g·cm) | Ref. |
|---|---|---|---|---|
| Arborio | 19.6 | [1] | – | |
| Argo | 24.2 | [1] | – | |
| Augusto | 17.7 | [1] | 5.5 | [1] |
| Baldo | 17.7 / 14.36 | [1] / [2]ᵃ | 4.9 | [1] |
| Balilla | 19.1 | [1] | 6.0 | [1] |
| Basmati | 19.89 | [2]ᵇ | – | |
| Carnaroli | 24.1 | [1] | – | |
| Castelmochi | 0.5 | [1] | 10.3 | [1] |
| CRLB1 | 25.6 | [1] | 1.7 | [1] |
| CRW3 | 0.7 | [1] | 13.0 | [1] |
| Gladio | 24.7 | [1] | 1.8 | [1] |
| Loto | 18.0 | [1] | 5.3 | [1] |
| Ribe | 19.0 | [1] | – | |
| Ris Rus | 23.5 | [1] | 3.1 | [1] |
| Roma | 18.2 | [1] | – | |
| Rosa Marchetti | 19.9 | [1] | – | |
| Samba | 17.8 | [1] | 7.2 | [1] |
| Sant'Andrea | 18.0 | [1] | 5.2 | [1] |
| Selenio | 17.4 | [1] | 5.0 | [1] |
| Thaibonnet | 25.0 | [1] | 1.4 | [1] |
| Ulisse | 16.8 | [1] | 5.1 | [1] |
| Vialone Nano | 23.9 | [1] | – | |
| Volano | 16.4 | [1] | 4.3 | [1] |
| Yume | 18.8 | [1] | 4.7 | [1] |

ᵃ Zhao accession no. 264 "Baldo" (Italy, admixed subpopulation), matched to the cultivar as an *exact* match.
ᵇ Zhao accession no. 12 "Basmati" (Pakistan, aromatic subpopulation), a *representative* match: Basmati is a group of varieties, and this accession stands in for it.

The match details come from the observation's `:matchedAccessionId`, `:matchedAccessionName`, `:matchQuality` and `:matchNotes` properties.

## Sources

1. **Ente Nazionale Risi**, *Dati_riso_rev.01* — milled-rice (*riso lavorato*) traits of the main Italian varieties: amylose (%) and *collosità* (stickiness, g·cm), plus grain size, crystallinity, *consistenza* and recommended use. Spreadsheet `../genopheno/Dati_riso_rev.01.enterisi.it.xlsx`, from <https://www.enterisi.it/>. The file does not state the measurement method, harvest year or publication date (its metadata show it was created in 2009 and last modified in April 2026); obtain these from the Ente Nazionale Risi for a formal citation.
2. **Zhao K, et al.** Genome-wide association mapping reveals a rich genetic architecture of complex traits in *Oryza sativa*. *Nature Communications* 2, 467 (2011). doi:[10.1038/ncomms1467](https://doi.org/10.1038/ncomms1467), PMID [21915109](https://pubmed.ncbi.nlm.nih.gov/21915109/). Values from Supplementary Data 3 (`../genopheno/zhao2011_phenotypes.csv`), measured on a gene-bank accession matched by hand to the cultivar.

## Things to keep in mind

- **Stickiness comes only from source [1].** No other source in the dataset measures it, so the 8 varieties with a dash have no stickiness value at all.
- **The two amylose values for Baldo differ** (17.7% vs 14.36%): different samples, labs and possibly methods. They should be reported side by side, not averaged. This is consistent with `../genopheno/phenotypes.md`, where the Zhao 2011 data place the Italian accessions at lower amylose (14.4–16.3%) than the Ente Nazionale Risi figures.
- **Four varieties have neither trait:** Black Venere, Bomba, Jasmine and Nishiki.
- **Values describe the cultivar, not a recipe.** To relate them to recipes, follow recipe → `:IngredientUsage` → rice ingredient → `:isDerivedFromVariety` → variety (see `carnaroli_recipes.py`). Recipes that just say "riso" are linked to generic rice and have no cultivar.
