# Rice Recipe Ontology — Project Summary & Usage Guide

## 1. Current Status (`0.4.2`)

The ontology and knowledge graph are split cleanly into schema (**TBox/RBox**), reference vocabulary, and generated instance data (**ABox**):

| File | Role | Status / Contents |
|---|---|---|
| `rice.0.4.2.ttl` | **TBox + RBox** (pure schema) | Latest ontology (`http://example.com/rice/0.4.2`): `722` triples, `22` classes, `27` object properties, `66` datatype properties, `0` individuals |
| `rice-traits.ttl` | **Reference Vocabulary (ABox)** | `26` canonical `:Trait` individuals (`:AmyloseContent` … `:SeedColor`), `owl:imports <http://example.com/rice>` (`105` triples) |
| `rice-abox.ttl` | **Dataset ABox** | Generated from `recipes/` and `genopheno/`, `owl:imports <http://example.com/rice>` and `<http://example.com/rice-traits>` (`43,471` triples) |
| `build_abox.py` | **ABox Generator** | Python script (`rdflib`) that builds `rice-abox.ttl` from the JSON and CSV sources |

### Sources Considered in `rice-abox.ttl`
Verified against the generated graph (`43,471` triples across `5` `:Dataset` individuals):

- **Recipe datasets (`468` `:Recipe` individuals total; `483` in the sources, `15` excluded as non-rice recipes, see §3 *Scope*)**:
  - `recipes/giallozafferano/ricette_riso.json` → `dataset_giallozafferano_it` (`249` Italian recipes). **Only `ricette_riso.json` was used under `recipes/giallozafferano/`** (`ricette_riso_non_italiane.json` and `ricette_riso_originale.json` were excluded in the default build; `--include-non-italian` adds `ricette_riso_non_italiane.json` if needed).
  - `recipes/AccademiaItalianaDellaCucina/ricette_riso.json` → `dataset_accademia` (`155` of the `170` recipes in the file: the `15` sauces, broths, soups and side dishes with no rice are excluded; one recipe, *Risotto alla gallurese*, is corrected by adding the missing rice; the full unfiltered `ricette.json` is not loaded).
  - `recipes/kfoodarchive/rice_recipes_kfoodarchive.json` → `dataset_kfoodarchive` (`24` recipes).
  - `recipes/mykoreankitchen/rice_recipes_mykoreankitchen.json` → `dataset_mykoreankitchen` (`40` recipes).
- **Genotype & phenotype datasets (`dataset_genopheno`)**:
  - `genopheno/cultivar_genotype_phenotype.csv`: `28` `:Variety` cultivars, Ente Nazionale Risi milled-rice traits, and RiceVarMap/Zhao/NCBI genotype accessions (`14` `:Genotype` individuals).
  - `genopheno/ncbi_carnaroli_vialone_nano.csv`: NCBI SRA/BioSample sequencing metadata (`used_in_ontology == "yes"` rows joined onto `:Genotype`).
  - `genopheno/cultivar_phenotypes_ricevarmap.csv`: `34` cultivar trait observations from Zhao et al. 2011 and Xie et al. 2015.
  - `genopheno/rice_type_phenotypes_korea.csv`: `22` population-level aggregate trait observations for the `2` `:RiceType` individuals (`RiceShortGrain` and `RiceGlutinous`).
  - *(Intermediate/raw `genopheno/` files such as `zhao2011_phenotypes.csv`, `grain_quality_*.csv`, `3k_rg_accessions_*.csv`, and `Dati_riso_rev.01.enterisi.it.xlsx` are upstream sources already consolidated into the 4 CSVs above, so `build_abox.py` does not read them directly.)*

### Generated ABox Summary (`rice-abox.ttl`)
- **Culinary Entities**: `1,088` `:Ingredient`, `31` `:Rice`, `6` `:RiceProduct`, `4,881` `:IngredientUsage`, `810` `:PreparationStep`, `44` `:Unit`, `39` `:NutritionInformation`
- **Rice Genotypes & Phenotypes**: `28` `:Variety`, `2` `:RiceType` (`RiceShortGrain`, `RiceGlutinous`), `14` `:Genotype`, `26` `:Phenotype`, `203` `:TraitObservation`, `17` `:Study`
- **Rice Linking Breakdown**: `259` recipes link to a named cultivar `:Variety`, `21` link to a `:RiceType`, `193` use generic `:Rice` without a specified variety or type, and `9` use a `:RiceProduct` (for `6` of them it is the only rice ingredient). Every one of the `468` recipes has at least one `:Rice` or `:RiceProduct` ingredient (categories overlap when a recipe uses several rice ingredients).

### Version Progression
- `rice.0.1.owl` → `rice.0.2.*`: Initial cleanup from Onto4ALL export.
- `rice.0.3.owl` → `rice.0.3.1.*` → `rice.0.3.2.owl`: Introduced reified `Ingredient` usages, `Unit`, `PreparationStep` keys, and `Dataset` ↔ `Variety` links.
- `rice.0.3.3.owl` / `.ttl`: Re-modeled **`Ingredient` as a subclass of `Food`** (`Rice ⊑ Ingredient ⊑ Food`) and moved per-recipe quantities/units/notes to `IngredientUsage` (with `hasIngredient` derived via property chain `(hasIngredientUsage, usesIngredient)`).
- `rice.0.4.ttl`: Extended the schema for all `recipes/` metadata (cuisine, region, category, nutrition, provenance, raw quantities, step groups/images) and `genopheno/` data (`Genotype`, `Phenotype`, `Trait`, `TraitObservation`, `Study`, `RiceType`, aggregate stats).
- `rice.0.4.1.ttl` + `rice-traits.ttl`: Replaced all `owl:unionOf` expressions with named superclasses (`RiceClassification`, `ScientificRecord`) for cleaner WebVOWL diagrams, and separated the TBox from the ABox (`rice-traits.ttl` and `rice-abox.ttl`).
- `rice.0.4.2.ttl`: Made the **rice-recipe scope explicit in the schema**: tightened `Recipe ⊑ ∃ hasIngredient . Rice` (was `. Ingredient`) and `Recipe ⊑ ∃ hasIngredientUsage . (IngredientUsage ⊓ ∃ usesIngredient . Rice)`, and added **`:RiceProduct ⊑ :Rice`** for rice flour/starch and prepared rice dishes used as ingredients. The ABox was aligned accordingly (non-rice recipes excluded, one source omission fixed); see §3 *Scope*.

---

## 2. What Is a TBox vs. an ABox?

In OWL / Description Logics, an ontology knowledge base is divided into two (or three) layers:

1. **TBox (Terminological Box) — *The Schema / Vocabulary Rules***
   - Defines **what kinds of things exist** (`owl:Class`), **how classes relate** (`rdfs:subClassOf`, `owl:AllDisjointClasses`), and **structural constraints** (`owl:Restriction`, `owl:hasKey`).
   - Also commonly includes the **RBox (Role Box)** — property definitions (`owl:ObjectProperty`, `owl:DatatypeProperty`), domains/ranges, `owl:inverseOf`, `owl:FunctionalProperty`, and `owl:propertyChainAxiom`.
   - *Example from `rice.0.4.2.ttl`*:
     - `:Rice rdfs:subClassOf :Ingredient` ("every rice is an ingredient")
     - `:PreparationStep` has `owl:hasKey ( :isPreparationStepOf :stepNumber )` ("each step number is unique within a recipe")
     - `:hasIngredient` has `owl:propertyChainAxiom ( :hasIngredientUsage :usesIngredient )`

2. **ABox (Assertional Box) — *The Actual Data / Facts***
   - Contains **specific individuals** (`owl:NamedIndividual`) and **facts about them** using the TBox classes and properties.
   - *Examples from `rice-traits.ttl` and `rice-abox.ttl`*:
     - `data:RiceCarnaroli a :Variety`
     - `data:recipe_giallozafferano_it_5_arancini_di_riso a :Recipe`
     - `data:obs_ricearborio_ente_amylosecontent :observesTrait :AmyloseContent ; :numericValue "19.6"^^xsd:decimal`

**Why keep them separate?**
You can evolve or inspect the schema (`rice.0.4.2.ttl`) in WebVOWL/Protégé without loading `44,000+` data triples, and you can regenerate `rice-abox.ttl` whenever `recipes/` or `genopheno/` updates without touching the schema.

---

## 3. Core Modeling Design (`0.4.2`)

- **Culinary Hierarchy**: `RiceProduct ⊑ Rice ⊑ Ingredient ⊑ Food` (`Rice` is always an `Ingredient`, every `Ingredient` is a `Food`, and a `RiceProduct` such as rice flour or leftover risotto is a kind of `Rice`).
- **Reified Usages (`IngredientUsage`) & Double Link on `hasIngredient`**:
  - Quantities (`hasQuantity` / `rawQuantityText`), units (`hasUnit`), groups (`ingredientGroup`), and notes (`preparationNote`) live on `:IngredientUsage` rather than on the food itself, so a single `:Ingredient` or `:Rice` individual can be shared across many recipes without conflicting functional values.
  - Because of this, `:Recipe` links to `:Ingredient` through two complementary paths:
    1. **Detailed n-ary path**: `:Recipe` ↔ `:IngredientUsage` → `:Ingredient` (captures amounts, units, groups, and notes).
    2. **Direct shortcut (`:hasIngredient` / `:isIngredientOf`)**: derived via `owl:propertyChainAxiom ( :hasIngredientUsage :usesIngredient )`, allowing OWL reasoners and queries to read `:Recipe :hasIngredient :Ingredient` directly without traversing `IngredientUsage`.
  - **Why both links are needed:** neither path alone serves every use. The n-ary path is the only place where usage-specific facts (how much, in what unit, in which group) can be stated without clashing across recipes, but it is verbose to query and opaque to class-level reasoning; the direct `:hasIngredient` edge is what lets us write simple queries ("which recipes contain Arborio?") and class expressions such as `∃ hasIngredient . Rice`. Deriving the shortcut via the property chain keeps the two consistent by construction, with no duplicated data to maintain.
  - Ownership links also use explicit **`owl:inverseOf` pairs** (`:hasIngredientUsage` / `:isIngredientUsageOf`, `:hasPreparationStep` / `:isPreparationStepOf`, `:hasIngredient` / `:isIngredientOf`), because the child-to-recipe direction is required to assert `owl:FunctionalProperty`, `owl:qualifiedCardinality "1"`, and `owl:hasKey ( :isPreparationStepOf :stepNumber )`.
- **Existential Quantification (`∃` / `owl:someValuesFrom`)**:
  - `:Recipe` defines three `owl:someValuesFrom` (`∃`) restrictions: `∃ hasIngredient . Rice`, `∃ hasIngredientUsage . (IngredientUsage ⊓ ∃ usesIngredient . Rice)`, and `∃ hasPreparationStep . PreparationStep`. (Up to `0.4.1` the first two were `∃ hasIngredient . Ingredient` and `∃ hasIngredientUsage . IngredientUsage`; they remain entailed since `Rice ⊑ Ingredient`.)
  - These enforce the **minimum structural definition** of a valid recipe — every recipe must have **at least one** rice ingredient (with a usage) and **at least one** preparation step — while leaving the maximum open (`1..N`). (In contrast, `:Variety` intentionally has *no* `∃` restrictions on `:hasGenotype` or `:hasPhenotype`, since several cultivars in `genopheno/` lack one of the two.)
  - **Why an existential restriction between `Recipe` and `Ingredient`:** a recipe without ingredients is not a recipe, so this axiom captures the essential meaning of the class rather than a data-quality preference. Stating it on the direct link (and not only on `IngredientUsage`) makes the requirement independent of how ingredient details are recorded, lets a reasoner infer that every recipe has some `Food` (since `Ingredient ⊑ Food`), and supports class expressions over ingredients. Since this is a dataset of rice recipes, every recipe is by definition a rice recipe, so in `0.4.2` the restriction is tightened to `Recipe ⊑ ∃ hasIngredient . Rice`: a reasoner infers that each recipe contains some `Rice` (and, via `Rice ⊑ Ingredient`, the generic `∃ hasIngredient . Ingredient` still holds) even when the rice is not explicitly asserted. The usage-level restriction is tightened in the same way so that the rice is also reachable through an `IngredientUsage`, keeping the two links of the double path aligned. Under the Open World Assumption it does not reject incomplete data: it tells the reasoner that an ingredient exists even when none is explicitly asserted.
- **Scope: Rice Recipes Only (data choices made in `0.4.2`)**:
  - The tightened axiom is a *definition*, not a filter: under the Open World Assumption a recipe with no asserted rice would not be rejected, the reasoner would just invent an anonymous rice ingredient for it. That is wrong for a sauce or a broth, so the ABox must actually satisfy the axiom. A check on the `0.4.1` ABox found `22` of `483` recipes with no `:Rice` ingredient; they were handled in three ways.
  - **Non-rice recipes are excluded from the dataset (`15` recipes, all from Accademia Italiana della Cucina)**: sauces, broths, soups and side dishes that the source lists among its rice recipes because they accompany or are used in a rice dish, but that contain no rice themselves (*Salsa di pomodori secchi*, *Salsa genovese* ×2, *Sugo di agnello al finocchietto*, *Sugo di seppie*, *Zuppa di rane*, *Zuppa di spinaci*, *Involtino di verze*, *Peperonata* ×3, *Barbagiuai*, *Pistadein modenesi*, *Quaglia tartufata alla crema*, *Brodo di fagioli*). Modelling them as component recipes was considered and rejected as out of scope. `build_abox.py` applies the rule generically (`prune_recipes_without_rice`): after classification, any recipe with no `:Rice`/`:RiceProduct` usage is dropped together with its usages, steps and nutrition, along with ingredients, units, regions and categories left unreferenced, and the excluded recipes are printed at build time. Their IRIs are not reused, so the IRIs of the remaining recipes do not change.
  - **Source omission fixed (*Risotto alla gallurese*)**: the Accademia ingredient list omits rice although the procedure says *"Cuocere il riso nel sugo"*. `build_abox.py` adds an unquantified `riso` line (`ACCADEMIA_INGREDIENT_FIXES`, keyed by the recipe URL), which resolves to generic `:Rice`. The fix lives in the generator rather than in the source JSON so that `recipes/` stays an unmodified copy of the source.
  - **`:RiceProduct ⊑ :Rice` for rice that is not plain grain (`6` recipes rescued, `9` affected overall)**: rice products (`farina di riso`, `amido di riso`, `wet milled rice flour`, and by rule also rice paper, rice cream, rice noodles and rice cakes) and prepared rice dishes reused as an ingredient (`risotto allo zafferano`, `risotto alla parmigiana`, `risotto bianco` in *Supplì*, *Crocchette di riso*, *Riso al salto*, *Disco di riso*, *Agnolotti alla canavesana*) are typed `:RiceProduct`. Recipes such as *Garaetteok* (rice flour) and leftover-risotto dishes are rice recipes, and making `RiceProduct` a subclass of `Rice` satisfies the axiom without adding a disjunction, while still letting queries tell plain grain apart from products. Rice-derived **condiments and beverages** (rice vinegar, rice wine, rice syrup, rice milk, rice-bran oil) stay plain `:Ingredient`: a dish seasoned with rice vinegar is not a rice recipe. *"Chicchi di riso"* is also kept as a plain ingredient, because in the sources it names a rice-shaped pasta.
  - Classification order in `classify_rice_ingredient`: condiment/false-friend patterns → plain `:Ingredient`; rice-product patterns → `:RiceProduct`; the word `riso`/`rice` or a cultivar name → `:Rice` (grain); `risotto`/`risotti` with no grain mention → `:RiceProduct`. Apart from the gallurese fix and the `6` reclassified products, no ingredient assignment changed with respect to `0.4.1`.
- **Cultivars vs. Generic Grain Types (`RiceClassification`)**:
  - `:Variety` = named botanical cultivars (e.g., *Carnaroli*, *Arborio*, *Baldo*) that can carry a `:Genotype` and cultivar-level `:Phenotype`.
  - `:RiceType` = broad culinary types (e.g., `RiceShortGrain`, `RiceGlutinous`) carrying population-level aggregate `:TraitObservation`s (`sampleSize`, `medianValue`, `minValue`, `maxValue`).
  - `:Rice` ingredients can link to `:Variety` (`:isDerivedFromVariety`), `:RiceType` (`:hasRiceType`), or neither (generic *"rice"*).
- **Scientific Records (`ScientificRecord`)**: `:Genotype`, `:Phenotype`, and `:TraitObservation` share `:ScientificRecord` so provenance (`:fromStudy` → `:Study`) applies uniformly without `owl:unionOf` nodes.

---

## 4. How to Use It

### Regenerate the ABox
Requires Python 3.8+ and `rdflib`:

```bash
# Default build (468 rice recipes: Italian GZ, Accademia, K-Food Archive, My Korean Kitchen + genopheno;
# 15 non-rice Accademia recipes are excluded and listed on stdout)
python3 build_abox.py

# Include the 79 non-Italian GialloZafferano recipes (547 recipes total)
python3 build_abox.py --include-non-italian

# Custom output path
python3 build_abox.py -o custom-abox.ttl
```

### Inspect or Reason Over the Ontology
- **Visualize schema only (WebVOWL / Protégé)**: load `rice.0.4.2.ttl`.
- **Full knowledge graph (Protégé / GraphDB / Apache Jena / `rdflib`)**: load `rice-abox.ttl` (which imports `rice.0.4.2.ttl` and `rice-traits.ttl`) or load all three files together.

### Querying with SPARQL (`rdflib` or a Triple Store)

> **Important note on inverse properties & property chains:**
> `build_abox.py` materializes one direction for ownership links (`:isInDataset`, `:isIngredientUsageOf`, `:isPreparationStepOf`, `:isObservationOfPhenotype`) to avoid duplicating triples.
> - If you run an **OWL reasoner** (e.g., GraphDB OWL2-RL, HermiT, Pellet), inverse links (`:containsRecipe`, `:hasIngredientUsage`, `:hasPreparationStep`, `:hasTraitObservation`) and `:hasIngredient` are inferred automatically.
> - In **plain SPARQL without reasoning** (e.g., bare `rdflib`), traverse the materialized direction (or use `^` for inverse paths):
> - Likewise, `:RiceProduct` individuals are typed only as `:RiceProduct`. Without a reasoner, `?x a :Rice` matches plain grain only; to include rice products, use `?x a/rdfs:subClassOf* :Rice` (with the TBox loaded) or `VALUES ?c { :Rice :RiceProduct } ?x a ?c`.

```sparql
PREFIX : <http://example.com/rice#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

# Find recipes using Carnaroli or Arborio, together with amylose content and genotype accession
SELECT ?recipeLabel ?varietyLabel ?accession ?amylose WHERE {
  ?usage a :IngredientUsage ;
         :isIngredientUsageOf ?recipe ;
         :usesIngredient ?rice .
  ?rice a :Rice ;
        :isDerivedFromVariety ?variety .
  ?variety rdfs:label ?varietyLabel ;
           :hasPhenotype ?pheno .
  OPTIONAL { ?variety :hasGenotype [ :accessionId ?accession ] . }
  ?obs :isObservationOfPhenotype ?pheno ;
       :observesTrait :AmyloseContent ;
       :numericValue ?amylose .
  ?recipe rdfs:label ?recipeLabel .
  FILTER(LANG(?varietyLabel) = "en")
}
LIMIT 20
```

```sparql
PREFIX : <http://example.com/rice#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

# Compare recipes with cultivar vs. rice type vs. unspecified rice
SELECT ?kind (COUNT(DISTINCT ?recipe) AS ?recipes) WHERE {
  ?usage a :IngredientUsage ;
         :isIngredientUsageOf ?recipe ;
         :usesIngredient ?rice .
  ?rice a :Rice .
  BIND(
    IF(EXISTS { ?rice :isDerivedFromVariety ?v }, "cultivar",
      IF(EXISTS { ?rice :hasRiceType ?t }, "rice_type", "generic_rice")
    ) AS ?kind
  )
}
GROUP BY ?kind
```

### Example: Get All Recipes Made with the Arborio Variety

Works directly on `rice-abox.ttl` without an OWL reasoner (returns `25` recipes, e.g., *ARANCINE DI RISO*, *Ciambella di riso ripiena di melanzane*, *Insalata di riso*):

```sparql
PREFIX : <http://example.com/rice#>
PREFIX data: <http://example.com/rice/data#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?recipe ?recipeLabel ?datasetLabel WHERE {
  ?usage a :IngredientUsage ;
         :isIngredientUsageOf ?recipe ;
         :usesIngredient ?rice .
  ?rice a :Rice ;
        :isDerivedFromVariety data:RiceArborio .
  ?recipe rdfs:label ?recipeLabel .
  OPTIONAL {
    ?recipe :isInDataset ?ds .
    ?ds rdfs:label ?datasetLabel .
  }
}
ORDER BY ?recipeLabel
```

*(With an OWL reasoner materializing `:hasIngredient`, the body simplifies to `?recipe :hasIngredient [ :isDerivedFromVariety data:RiceArborio ]`.)*
