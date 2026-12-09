# work_with_onto

Python scripts for working with the Rice Recipe Ontology (`rice.0.4.2.ttl`, `rice-traits.ttl`, `rice-abox.ttl`) from the parent folder: materializing OWL inferences and querying the knowledge graph with SPARQL.

## Setup

The folder contains a virtual environment (`.venv/`) with `rdflib` 7.6 and `owlrl` 7.6. To recreate it:

```bash
cd work_with_onto
python3 -m venv .venv
.venv/bin/pip install rdflib owlrl
```

Run the scripts with `.venv/bin/python <script>`, or activate the environment first with `source .venv/bin/activate`.

The scripts read the ontology files from the parent folder (`..`), so they work from any current directory. If the ABox changes (`python3 ../build_abox.py`), rerun `materialize.py` to refresh the inferred graph.

## Files

| File | What it is |
|---|---|
| `materialize.py` | Computes the OWL 2 RL inferences and writes `rice-abox-inferred.ttl` |
| `carnaroli_recipes.py` | Lists all recipes that use Carnaroli rice |
| `amylose_stickiness.rq` | SPARQL query: amylose content and stickiness of every rice variety, with unit, study and study URI |
| `example.md` | Worked example: the amylose/stickiness query, the resulting table with sources, and notes on how to read it |
| `beyond_llm_demo.py` | Demo: six kinds of question the knowledge graph answers better than an LLM (joins across sources, counts, unknowns, provenance, definitions, inference) |
| `beyondLLM.md` | Explanation of the demo, with its results, compared with the answers of three LLMs without the graph, and where an LLM does better |
| `llm_baseline_answers.md` | Prompt and full answers of the three LLMs (Claude Opus, Sonnet, Haiku) used as the baseline |
| `rice-abox-inferred.ttl` | Output of `materialize.py` (generated, ~10 MB) |

## `materialize.py`: OWL 2 RL reasoning

```bash
.venv/bin/python materialize.py                 # writes rice-abox-inferred.ttl
.venv/bin/python materialize.py -o other.ttl    # custom output path
```

It loads the TBox (`rice.0.4.2.ttl`), the trait vocabulary (`rice-traits.ttl`) and the dataset (`rice-abox.ttl`) into one `rdflib` graph, then applies `owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)`: the OWL 2 RL rules are applied until no new triple can be derived. The result is serialized to Turtle.

What the closure adds (44,298 → 101,418 triples, about 40 seconds):

- **Inverse properties**: the ABox stores only one direction of each ownership link (`:isIngredientUsageOf`, `:isPreparationStepOf`, `:isInDataset`, `:isObservationOfPhenotype`); the closure adds the other (`:hasIngredientUsage`, `:hasPreparationStep`, `:containsRecipe`, `:hasTraitObservation`).
- **The property chain**: `:hasIngredient` is derived from `:hasIngredientUsage ∘ :usesIngredient`, so `?recipe :hasIngredient ?ingredient` can be queried directly.
- **Class hierarchy**: individuals get all their superclasses, e.g. a `:RiceProduct` is also a `:Rice`, `:Ingredient` and `:Food`.
- **Domains and ranges**: types implied by the properties an individual uses.

Limits: OWL 2 RL is a rule-based subset of OWL. It does not reason with existential restrictions such as `Recipe ⊑ ∃ hasIngredient . Rice` (it never creates the anonymous individuals they imply) and is not a full consistency check. For that, use a DL reasoner such as HermiT (Protégé or ROBOT). Because of the Open World Assumption, no reasoner reports a recipe without rice: check that with SPARQL or SHACL.

The closure also adds many generic triples (reflexive `owl:sameAs` statements for every resource and literal, datatype facts), which is why the triple count grows so much.

### Workaround for an owlrl bug with `owl:hasKey`

owlrl 7.x implements the `owl:hasKey` rule incorrectly: it compares every key property **except the last one**. The ontology declares `:PreparationStep owl:hasKey ( :isPreparationStepOf :stepNumber )`, so owlrl compared only the recipe and concluded that all the steps of a recipe are the same individual (`step_1 owl:sameAs step_2 …`). Because `:stepNumber` is functional, it then concluded that the literals `1 = 2 = … = 28`, and the error spread to every `xsd:positiveInteger` value: for instance *Riso e ortiche* ended up with 28 values for `:servings` instead of 4.

`materialize.py` therefore removes the `owl:hasKey` axioms before the closure and adds them back afterwards. The key is a uniqueness constraint that `build_abox.py` already satisfies (step IRIs are built from recipe and step number), so no correct inference is lost. The script prints the number of non-reflexive `owl:sameAs` links between IRIs as a sanity check: it must be `0`.

## `carnaroli_recipes.py`: recipes with Carnaroli rice

```bash
.venv/bin/python carnaroli_recipes.py                     # plain ABox
.venv/bin/python carnaroli_recipes.py --inferred          # inferred graph
.venv/bin/python carnaroli_recipes.py --csv carnaroli.csv # also save a CSV
```

It prints the number of recipes and, for each one, its title, the amount of rice, the source dataset and the source URL:

```
176 recipes use Carnaroli rice

- Anello di riso con cuore di mozzarella e gamberi  [500.0 gram]  (GialloZafferano Italian Rice Recipes)
    https://...
```

The script has two SPARQL queries:

- **Plain mode (default)** loads only `../rice-abox.ttl`. It follows the links actually stored in the data: ingredient usage → recipe (`:isIngredientUsageOf`), usage → ingredient (`:usesIngredient`), ingredient → cultivar (`:isDerivedFromVariety data:RiceCarnaroli`). Because it goes through the `:IngredientUsage`, it can also return the quantity (`:hasQuantity`), unit (`:hasUnit`) or unparsed quantity text (`:rawQuantityText`). It is fast (a few seconds).
- **Inferred mode (`--inferred`)** loads `rice-abox-inferred.ttl` and uses the direct `:hasIngredient` link produced by the property chain. The query is shorter but returns only title and URL, and loading the larger file is slower. Run `materialize.py` first.

Both modes return the same 176 recipes.

Details handled by the queries:

- Units have both an English and an Italian label: only the `@en` label is kept, otherwise each row would appear twice.
- Korean recipes also have a `@ko` title: it is filtered out for the same reason.
- Recipes that say only "riso" without a cultivar are linked to generic rice (`data:ing_rice_generic`) and are not counted: the dataset does not say which cultivar they use.

To query another cultivar, replace `data:RiceCarnaroli` with its IRI, e.g. `data:RiceArborio` or `data:RiceVialoneNano` (the 28 cultivars are the `:Variety` individuals in `rice-abox.ttl`).

## `amylose_stickiness.rq`: amylose and stickiness per variety

A standalone SPARQL query (one row per variety / trait / study) that works on the plain ABox. Run it with:

```bash
.venv/bin/python -c "import rdflib; g = rdflib.Graph(); g.parse('../rice-abox.ttl'); [print(*r, sep=' | ') for r in g.query(open('amylose_stickiness.rq').read())]"
```

Varieties carry an `@en` and an `@it` label ("Arborio", "Riso Arborio"), so the query keeps the English one. The `g*cm` unit has an untagged label, so the unit filter accepts `@en` or no language tag.

## SPARQL tips for this graph

- Without inference, always go through the stored direction: `?usage :isIngredientUsageOf ?recipe ; :usesIngredient ?ingredient`.
- Without inference, `?x a :Rice` does not match rice products (rice flour, leftover risotto). Use `VALUES ?c { :Rice :RiceProduct } ?x a ?c`. In the inferred graph, `?x a :Rice` covers both.
- `rdflib`'s SPARQL engine evaluates patterns in the order written: start with the most selective pattern (e.g. the cultivar) to keep queries fast.
- See `../llm_prompt.md` for the full schema summary and more example queries.
