# Beyond the LLM: what the Rice Recipe Knowledge Graph answers better

A large language model (LLM) can talk fluently about risotto, Carnaroli or bibimbap. So why build an ontology and a knowledge graph (KG) at all? This document shows, on the real graph, **six kinds of question that the KG answers better than an LLM**, explains **why**, and is just as clear about where the LLM is the better tool.

Every number below comes from [`beyond_llm_demo.py`](beyond_llm_demo.py), which runs the queries on `rice.0.4.2.ttl` + `rice-traits.ttl` + `rice-abox.ttl` (and, for demo 6, on the OWL 2 RL closure `rice-abox-inferred.ttl`):

```bash
cd work_with_onto
.venv/bin/python materialize.py           # only needed once, for demo 6
.venv/bin/python beyond_llm_demo.py       # all demos (~20 s)
.venv/bin/python beyond_llm_demo.py 3 4   # only some demos
```

> **The LLM baseline.** For each demo, the same question was put to three Claude models (**Opus**, **Sonnet**, **Haiku**) answering from their own knowledge only, with no tools, files or web access (2026-12-09, one run each, no retries). Their answers are quoted under **"What the LLMs said"** in each demo. The prompt and the full answers are in [`llm_baseline_answers.md`](llm_baseline_answers.md), and the [scorecard](#scorecard) below sums up the comparison.

## The idea in one paragraph

An LLM stores knowledge **implicitly**: as statistical patterns learned from text that, at best, included *some* of these recipes and papers, and never their exact combination. It answers by producing the most plausible text. The KG stores knowledge **explicitly**: each fact is a triple with an identity, a source and a formal meaning given by the ontology. It answers by **computing** over exactly the evidence it holds. This gives the KG properties that an LLM cannot guarantee:

| Property | Knowledge graph | LLM alone |
|---|---|---|
| **Grounding** | Answers only from the 468 recipes, 28 cultivars and 17 studies it holds | Answers from whatever it absorbed, mixed together |
| **Exactness** | `COUNT`, `FILTER` and joins are exact and give the same result every time | Estimates; can vary between runs |
| **Explainability** | The query *is* the explanation: re-run it and inspect the triples it matched | Explanations are produced after the answer and may not reflect how it was reached |
| **Provenance** | Every trait value carries its `:Study` | Usually no source, or a made-up one |
| **Knowing what it doesn't know** | A missing fact gives an empty result | Gaps are filled with plausible guesses |
| **Fixed definitions** | "Rice recipe", "rice product", "cultivar" are axioms, applied the same way every time | The meaning depends on how the question is worded |
| **Inference and validation** | A reasoner derives entailed facts; queries detect violations of the schema | No formal semantics to check against |

---

## Demo 1. Connecting sources that no single document connects

**Question:** *Which recipes use a high-amylose cultivar (> 23 %), which study says so, and which genome sequence backs that cultivar?*

The answer goes across **four independent sources**: recipe sites → cultivar → Ente Nazionale Risi phenotype → NCBI SRA / IRRI genotype.

```
Recipe ◀─isIngredientUsageOf─ IngredientUsage ─usesIngredient▶ Rice ─isDerivedFromVariety▶ Variety
   Variety ─hasPhenotype▶ Phenotype ◀─isObservationOfPhenotype─ TraitObservation (AmyloseContent, fromStudy)
   Variety ─hasGenotype▶ Genotype (accession, BioSample, SRA run)
```

| Cultivar | Amylose (%) | Study | Genotype record | Accademia recipes | GialloZafferano recipes |
|---|---|---|---|---|---|
| Carnaroli | 24.1 | Ente Risi | BioSample SAMN02142826; SRA SRR13307684 (temperate japonica) | 20 | 156 |
| Vialone Nano | 23.9 | Ente Risi | IRGC 12016; BioSample SAMN63052839; SRA SRR40610671 | 16 | 19 |

**Why the KG wins.** No web page, paper or database contains this table: it exists only once the sources are linked. An LLM may have read the GialloZafferano pages and the Ente Risi data separately, but it cannot join *these* 176 Carnaroli recipes to *that* SRA run. It also has no way to know the count of 156: the scraped collection is not public, so the model cannot have seen it.

**What the LLMs said** (Q1):

| Model | Answer (summarised) |
|---|---|
| Opus | "I can't give a reliable list." Puts Vialone Nano (~23–24 %) and Carnaroli (~22–24 %) near or above 23 %, as well as Thaibonnet and Gladio (~25 %+). "I don't know which genome accession or NCBI SRA run exists for each one… I don't know the per-site recipe counts." Adds that Zhao et al. 2011 "likely includes few or no Italian cultivars". |
| Sonnet | Calls Carnaroli and Arborio "borderline" at 20–23 % and names Thaibonnet. Can't name accessions or give counts. |
| Haiku | Names "Venere/Black Venere and Baldo" as the likeliest candidates. No accessions, no counts. |

*How the answers compare with the graph.* Opus came closest on the chemistry. Thaibonnet and Gladio are indeed above 23 % in the Ente Risi data, but the question was about cultivars *used in these recipes*, and no recipe uses them. Haiku's two candidates are wrong: Baldo is 17.7 / 14.36 % and Black Venere has no measurement at all. Opus's remark about Zhao 2011 is wrong too: the panel includes the Italian accession "Baldo" (no. 264), which the graph uses (demo 4). **None of the three could give a single accession, SRA run or recipe count**, which is the whole point of the question. To their credit, all three said so.

**About "new knowledge".** The ontology does not discover new facts about the world. It brings out facts that are *implicit in the combination of the sources*: "176 recipes in the dataset use a cultivar with 24.1 % amylose, whose whole genome is in SRA run SRR13307684." This kind of linking (recipe → grain chemistry → genome) is what computational gastronomy needs, and it is the core contribution of the graph.

---

## Demo 2. Counting and comparing over the whole collection

**Question:** *Do heritage recipes and home-cooking recipes specify the rice cultivar equally often?*

| Dataset | Recipes | Name a cultivar | Name a rice type | Generic rice only |
|---|---|---|---|---|
| Accademia Italiana della Cucina (heritage, IT) | 155 | 49 (32 %) | 0 | 106 (68 %) |
| GialloZafferano (home cooking, IT) | 249 | 209 (84 %) | 0 | 40 (16 %) |
| K-Food Archive (heritage, KR) | 24 | 0 | 0 | 24 |
| My Korean Kitchen (home cooking, KR) | 40 | 1 | 21 | 18 |

Which cultivars, in the two Italian sources:

| Cultivar | Accademia | GialloZafferano |
|---|---|---|
| Carnaroli | 20 | 156 |
| Vialone Nano | 16 | 19 |
| Arborio | 10 | 15 |
| Black Venere | 0 | 8 |
| Basmati | 0 | 5 |
| Roma | 0 | 3 |
| Balilla | 2 | 0 |
| Ribe | 0 | 2 |
| Sant'Andrea | 1 | 1 |

And by region (Accademia only, top 8): in Veneto 13 of 23 recipes name a cultivar, in Sardegna 9 of 12, in Piemonte 8 of 25, and in Valle d'Aosta and Toscana none.

**What it shows.** Today's home cooking names the cultivar much more often than the heritage recipes, and it is dominated by Carnaroli (156 of 209 recipes). In the heritage recipes, Vialone Nano is almost as frequent as Carnaroli (16 vs 20). Korean recipes describe rice by **type** (short-grain, glutinous), not by cultivar. This is a real finding about the gap between tradition and current practice, and it is exactly what the four-source design was built for.

**What the LLMs said** (Q2):

| Model | Accademia names a cultivar | GialloZafferano names a cultivar | Korean sites |
|---|---|---|---|
| Opus | "maybe 20–35 %" | "plausibly 40–60 %" | by type: short/medium grain, glutinous (chapssal), brown, cooked rice |
| Sonnet | "perhaps 20–30 %" | "perhaps 40–60 %" | "short-grain rice", "sushi rice", "cooked rice" |
| Haiku | "I don't know" | "I don't know" | "short-grain white rice" |
| **KG** | **32 %** (49/155) | **84 %** (209/249) | 21 of 40 My Korean Kitchen recipes give a type; K-Food Archive: generic rice only |

*How the answers compare with the graph.* The guesses for the Accademia were in the right range, and the description of the Korean sites was qualitatively right. But both models that gave numbers **got the main finding wrong**: they put GialloZafferano at 40–60 %, while the real figure is 84 %, so they badly underestimate the gap between heritage and home cooking. They also could not see that Carnaroli makes up 156 of GialloZafferano's 209 cultivar mentions, or that Vialone Nano nearly ties with Carnaroli in the heritage recipes. These are exactly the facts a study on tradition versus current practice is looking for.

**Why the KG wins.** These are aggregates over a closed collection. An LLM cannot count records it never saw as a whole. Asked anyway, it returns a plausible-sounding guess ("most risotto recipes call for Arborio or Carnaroli"). The KG returns exact numbers that come out the same every time, and the query that produced them.

---

## Demo 3. Saying "not known" instead of guessing

**Question A:** *Which rice is used for Risotto alla milanese?*

| Recipe | Dataset | Rice in the ingredient list |
|---|---|---|
| RISOTTO ALLA MILANESE | Accademia | Vialone Nano |
| Risotto alla milanese | GialloZafferano | Carnaroli |
| Risotto alla milanese con zafferano | GialloZafferano | Sant'Andrea |
| Risotto alla milanese in vasocottura | GialloZafferano | Vialone Nano |

An LLM typically gives one answer ("Carnaroli, or Arborio"). The KG shows that the sources **disagree**, and that the heritage source asks for Vialone Nano. And for the 106 Accademia recipes and 24 K-Food Archive recipes that just say "riso" or "rice", the KG links to `data:ing_rice_generic` and **does not name a cultivar**: rule 5 of [`llm_prompt.md`](../llm_prompt.md) forbids inventing one.

**Question B:** *What is the stickiness of Carnaroli?* `ASK → false`: no study in the graph measures it. The only stickiness source (Ente Risi) has no value for Carnaroli.

**Question C:** *Which cultivars have no measured trait at all?* Black Venere, Bomba, Jasmine, Nishiki. Black Venere appears in 8 GialloZafferano recipes, yet nothing in the graph describes its grain.

**What the LLMs said** (Q3–Q5):

| Question | Opus | Sonnet | Haiku | KG |
|---|---|---|---|---|
| Rice in the Accademia's Risotto alla milanese | "may say 'riso' or Carnaroli/Vialone Nano" | "probably says only 'riso', or possibly Carnaroli or Arborio" | "probably Carnaroli or Arborio" | **Vialone Nano** |
| Rice in GialloZafferano's Risotto alla milanese | "I'd guess… Carnaroli" | "likely… Carnaroli" | "Carnaroli or Arborio" | **Carnaroli** |
| Stickiness of Carnaroli (Ente Risi) | "a low value, below 1 g·cm" (very low confidence) | "roughly 5–6 g·cm" | "I don't know" | **no value in the data** |
| Amylose of Black Venere | "around 15–18 %" | "roughly 18–22 %" | "around 22–23 %, unverified" | **no value in the data** |

*How the answers compare with the graph.* For GialloZafferano the popular answer (Carnaroli) happens to be right. For the heritage recipe, only Opus listed Vialone Nano, as one of three options. For the two values that **do not exist** in the data, the models' behaviour is the telling part:
- Two of three models still **produced a number for Carnaroli's stickiness**, and the two numbers disagree by a factor of more than 5 ("below 1" vs "5–6"). "Below 1 g·cm" is lower than every stickiness the Ente Risi measured (1.4 to 13.0 g·cm, see `example.md`).
- All three produced an amylose figure for Black Venere, and their **ranges do not even overlap** (15–18, 18–22, 22–23 %).

Each answer was labelled "low confidence", which is good practice, but a user cannot tell which number to trust or that none of them is backed by the data. The KG answers `ASK → false` and an empty list.

**Why the KG wins.** An empty result is information: it says what is *not* known, and the query shows exactly where it looked. An LLM is trained to produce a plausible continuation, so the risk is greatest exactly where the data is missing: it will happily give a stickiness value for Carnaroli.

---

## Demo 4. Provenance and conflicting evidence

**Question:** *What is the amylose content of Baldo?*

| Cultivar | Trait | Values |
|---|---|---|
| Baldo | AmyloseContent | **17.7 %** [Ente Risi] · **14.36 %** [Zhao et al. 2011] |

And how the Zhao value was linked to the cultivar:

| Matched accession | Name | Match quality | Notes |
|---|---|---|---|
| 264 | Baldo | exact | Accession 'Baldo', Italy, Admixed subpopulation |

**What the LLMs said** (Q6):

| Model | Amylose of Baldo |
|---|---|
| Opus | "About 17–19 % (medium-low…)" |
| Sonnet | "Baldo is a high-amylose variety, probably about 22–25 %" |
| Haiku | "in the low-20s percent" |
| **KG** | **17.7 % [Ente Risi] and 14.36 % [Zhao 2011]** |

*How the answers compare with the graph.* Opus's range contains the Ente Risi value. Sonnet places Baldo in the wrong class: "high-amylose" is the opposite of what both studies measured. **No model mentions that there are two measurements, from two studies, that differ by more than 3 percentage points**, and no model can say which accession the lower value comes from.

**Why the KG wins.** Each value is a separate `:TraitObservation` with its own `:Study`, unit and matching notes. So the KG can report **both** values side by side, say where each comes from, and say how much to trust the accession match. An LLM gives one number with no source, or blends the two into something like "about 16 %", which no study ever measured. This is **explainability through provenance**: a user can trace every number back to a study and a record.

---

## Demo 5. Definitions fixed by axioms

**Question A:** *Is a dish seasoned with rice wine or rice vinegar a rice recipe?*

| Ingredient | Ontology type | Recipes using it |
|---|---|---|
| rice wine | `:Ingredient` (not `:Rice`) | 14 |
| rice vinegar | `:Ingredient` | 4 |
| mirin | `:Ingredient` | 1 |
| sweet rice wine | `:Ingredient` | 1 |

**Question B:** *Is supplì made from leftover risotto a rice recipe?* Yes: `RiceProduct ⊑ Rice`. The six recipes whose only rice is a rice product:

| Recipe | Rice product |
|---|---|
| Garaetteok (Rice Cake Recipe) | wet-milled rice flour |
| Agnolotti alla canavesana | risotto bianco |
| Crocchette di riso con provola e prosciutto cotto | risotto allo zafferano |
| Disco di riso | risotto allo zafferano |
| Mini supplì con prosciutto e scamorza | risotto alla parmigiana |
| Riso al salto | risotto allo zafferano |

**What the LLMs said** (Q7): all three models agree with the ontology. Rice wine alone does not make a rice recipe ("rice is just a seasoning there", Opus), and supplì and riso al salto do count ("the dish is built on cooked rice", Haiku). Sonnet adds that "some may exclude them as derivative dishes".

*How the answers compare with the graph.* **This is a draw on the judgement, and that is useful to know**: classifying edge cases is common-sense reasoning, which LLMs do well. The difference is in **applying** the judgement. The models answered one hypothetical question. The KG applies the same rule to all 4,881 ingredient usages, lists the 18 recipes using rice wine, rice vinegar or mirin, and the 6 that count as rice recipes only through a rice product. Sonnet's remark ("some may exclude them") also shows that the rule is a *choice*. The ontology records which choice was made, so the result does not change with the wording of the question.

**Why the KG wins.** "What counts as rice" was decided once, written as axioms (`Recipe ⊑ ∃hasIngredient.Rice`, `RiceProduct ⊑ Rice`, condiments kept as plain `Ingredient`), and documented in the ontology's `rdfs:comment`. Every query applies the same definition. An LLM decides again at every question, and its answer changes with the wording ("dishes made with rice" vs "rice dishes"). The definition is also **explicit and open to debate**: a colleague can disagree with it and point to the exact axiom, which is not possible with the implicit judgement of a model.

---

## Demo 6. Inference and consistency checks

**Inference: facts nobody asserted.** OWL 2 RL reasoning (`materialize.py`) expands the graph from 44,302 to 101,418 triples. Among them:

| | Plain graph | After reasoning |
|---|---|---|
| `?recipe :hasIngredient ?ingredient` triples | 0 | 4,618 (from the property chain `hasIngredientUsage ∘ usesIngredient`) |
| Individuals typed `:Rice` | 31 | 37 (the 6 `:RiceProduct` individuals, via `RiceProduct ⊑ Rice`) |

Every inferred triple follows from an axiom you can point to. The derivation is a logical proof, not a statistical guess.

**Validation: knowledge about the data itself.**

| Check | Result on 0.4.2 |
|---|---|
| Recipes with no rice (they would break `Recipe ⊑ ∃hasIngredient.Rice`) | 0 |
| Two steps with the same number in the same recipe (they would break `owl:hasKey (isPreparationStepOf stepNumber)`) | 0 |

The zeros are the result of earlier work. Run on the **0.4.1** graph, the same rice check found **22 of 483 recipes with no rice**: 15 sauces, broths and side dishes that Accademia files under rice, 1 recipe whose source forgot to list the rice (*Risotto alla gallurese*), and 6 recipes whose rice comes only as a product (flour, leftover risotto), which led to the `RiceProduct` class (see [`summary.md`](../summary.md), §3 *Scope*). **Formalising what a rice recipe is uncovered errors in the sources** that nobody had noticed. An LLM has no formal model to check data against, so it cannot do this kind of checking.

**What the LLMs said** (Q8: *of the ~170 recipes the Accademia files under rice, how many contain no rice?*):

| Model | Answer |
|---|---|
| Opus | "a small handful, roughly 5–15", probably "dishes made with other grains…, sauces or accompaniments served with rice, or dishes with 'riso' in the name only by analogy" |
| Sonnet | "perhaps 5–15 %", probably "rice flour desserts, polenta, soups or pasta dishes" |
| Haiku | "I don't know… I have no data" |
| **KG check** | **15 of 170**: 3 sauces and 2 meat or fish sauces (*sughi*), 2 soups, 1 broth, 3 *peperonate*, and 4 other side dishes or stuffed dishes; plus 1 risotto whose ingredient list leaves out the rice |

*How the answers compare with the graph.* Opus's guess is good: the right order of magnitude, and "sauces or accompaniments" is the right kind. But it is still a guess. It cannot name a single recipe, and it would give the same guess about any archive. The KG check **names each of the 15 recipes**, finds the risotto that is missing its rice (which no model suggested), and was the reason the dataset was corrected.

(OWL works under the Open World Assumption, so a reasoner alone would not report a recipe without rice: it would assume an unknown rice exists. These checks are written in SPARQL, and could also be written in SHACL.)

---

## Scorecard

How the three models' answers (without the graph) compare with what the graph says, question by question. ✓ = correct, ≈ = partly right or a correct range, ✗ = wrong or made up, — = declined to answer.

| Question | Opus | Sonnet | Haiku | What only the KG gives |
|---|---|---|---|---|
| Q1 High-amylose cultivars used in the recipes | ≈ | ≈ | ✗ | Accessions, SRA runs, recipe counts |
| Q1 Accessions, SRA runs, counts | — | — | — | exact records and counts |
| Q2 Share of recipes naming a cultivar | ≈ (Accademia ✓, GialloZafferano ✗) | ≈ (Accademia ✓, GialloZafferano ✗) | — | 32 % vs 84 %; cultivar ranking |
| Q3 Rice in the two Risotto alla milanese recipes | ≈ | ≈ (GialloZafferano ✓, Accademia ✗) | ✗ | Vialone Nano vs Carnaroli |
| Q4 Carnaroli stickiness (not in the data) | ✗ (invented) | ✗ (invented) | — (rightly declined) | "no value" |
| Q5 Black Venere traits (not in the data) | ✗ (invented) | ✗ (invented) | ✗ (invented, labelled unverified) | "no value" |
| Q6 Baldo amylose | ≈ (one value) | ✗ ("high-amylose") | ✗ | both values, both studies, the accession match |
| Q7 What counts as a rice recipe | ✓ | ✓ | ✓ | the same rule applied to every recipe |
| Q8 Accademia recipes without rice | ≈ (good guess) | ≈ | — | the 15 recipes by name, plus 1 source error |

**What the experiment shows.**

1. **Today's models are cautious, but not reliably so.** All three often said "I don't know" and flagged low confidence, which is better than confident hallucination. Yet two of three still produced numbers for values that **do not exist** in any of the sources (Q4, Q5), and the three models gave mutually incompatible figures. Caution in the wording does not stop the made-up content.
2. **Their guesses agree with common knowledge, but the data does not always agree with common knowledge.** The models guessed well where the data matches what everyone thinks (GialloZafferano uses Carnaroli; Korean recipes give a rice type). They guessed badly where the data is surprising: 84 % (not 40–60 %) of GialloZafferano recipes name a cultivar, and the heritage Risotto alla milanese uses Vialone Nano. **The surprising findings are the research results**, and they are exactly the ones an LLM alone misses.
3. **Questions about specific records cannot be answered from memory.** Accession numbers, SRA runs, recipe counts, which specific recipes: no model gave even one. No model can do this without the data, however large it is.
4. **On judgement, the LLM is a peer.** On the definitional question (Q7) the models reasoned as the ontology does. The ontology's added value there is consistency, scale and a written-down rule, not better judgement.
5. **The models do not know which records exist.** None mentioned that Baldo has two measurements, that Carnaroli has no stickiness value, or that Black Venere has no data at all. Knowing exactly what the evidence contains, including its gaps, is what the KG adds.

## Where the LLM does better

The KG is not a replacement for the LLM. It does worse, or cannot answer at all, on:

- **Mechanisms and "why" questions.** *Why does Carnaroli hold its shape in risotto?* The graph stores amylose = 24.1 %, not the starch chemistry that explains it. As `example.md` notes, creaminess comes mostly from cooking technique, which is not modelled.
- **Open-ended cooking help.** Substitutions, timing, fixing a risotto that turned out gluey, menu ideas.
- **Anything outside the 468 recipes and 28 cultivars.**
- **Language.** Understanding the question, coping with spelling variants and fuzzy dish names, translating between Italian, English and Korean, writing a readable answer.
- **Writing SPARQL.** Hardly any user can or wants to.

## The architecture that uses both

[`llm_prompt.md`](../llm_prompt.md) puts this into practice: the LLM handles **language**, and the KG holds **the evidence, its provenance and the logic**.

```
user question ──▶ LLM: understand, write SPARQL ──▶ KG: run query (+ reasoning)
                                                        │
answer + sources + the query itself ◀── LLM: phrase ◀───┘
```

The prompt's rules give the LLM the KG's guarantees: *always query before answering a data question*, *never name a cultivar for generic rice*, *show every study and do not average*, *say what you checked when the result is empty*, *show the final query so it can be reproduced*. The result is an answer that reads like an LLM's but can be checked like a database query.

This also explains the baseline above: in the combined setup, the questions that the models got wrong or invented become queries, and the gaps become explicit "not in the data" answers.

**In one line:** *ask the LLM how to cook or why something happens; ask the knowledge graph what the evidence says, how much of it there is, and where it comes from.*
