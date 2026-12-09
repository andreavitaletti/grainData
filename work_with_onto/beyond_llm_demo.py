#!/usr/bin/env python3
"""
Demo: questions the Rice Recipe Knowledge Graph answers better than an LLM.

Runs the queries explained in beyondLLM.md and prints their results.
Demos 1-5 use the plain graph (TBox + traits + ABox, no reasoning);
demo 6 also loads the OWL 2 RL closure written by materialize.py.

Usage (from this folder):
  .venv/bin/python beyond_llm_demo.py            # all demos
  .venv/bin/python beyond_llm_demo.py 1 4        # only demos 1 and 4
"""

import os
import sys

import rdflib

HERE = os.path.dirname(os.path.abspath(__file__))
ONTO = os.path.dirname(HERE)
INFERRED = os.path.join(HERE, "rice-abox-inferred.ttl")

PREFIXES = """
PREFIX :     <http://example.com/rice#>
PREFIX data: <http://example.com/rice/data#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""

# ---------------------------------------------------------------------------
# Demo 1. Cross-source join: recipe -> cultivar -> amylose (study) -> genotype
# ---------------------------------------------------------------------------
Q1 = """
# Cultivars with amylose > 23 %, the study reporting it, the genotype record
# backing the cultivar, and how many recipes in each dataset use it.
SELECT ?variety ?amylose ?study ?accession ?subpop ?dataset
       (COUNT(DISTINCT ?recipe) AS ?recipes)
WHERE {
  ?v a :Variety ; rdfs:label ?variety ; :hasPhenotype ?ph .
  FILTER(langMatches(lang(?variety), "en"))
  ?obs :isObservationOfPhenotype ?ph ;
       :observesTrait :AmyloseContent ;
       :numericValue ?amylose ;
       :fromStudy ?st .
  FILTER(?amylose > 23)
  BIND(IF(?st = data:study_ente_nazionale_risi, "Ente Risi",
       IF(?st = data:study_zhao2011, "Zhao 2011", "Xie 2015")) AS ?study)
  ?rice :isDerivedFromVariety ?v .
  ?u :usesIngredient ?rice ; :isIngredientUsageOf ?recipe .
  ?recipe :isInDataset ?ds .
  BIND(STRAFTER(STR(?ds), "#dataset_") AS ?dataset)
  OPTIONAL { ?v :hasGenotype ?g .
             OPTIONAL { ?g :accessionId ?accession }
             OPTIONAL { ?g :subpopulation ?subpop } }
}
GROUP BY ?variety ?amylose ?study ?accession ?subpop ?dataset
ORDER BY DESC(?amylose) ?variety ?dataset
"""

# ---------------------------------------------------------------------------
# Demo 2. Counting over the whole collection: heritage vs. home cooking
# ---------------------------------------------------------------------------
Q2a = """
# Per dataset: recipes naming a cultivar, a rice type, or neither (generic rice only).
SELECT ?dataset (COUNT(?r) AS ?recipes) (SUM(?v) AS ?withCultivar)
       (SUM(?t) AS ?withRiceType) (SUM(1 - ?any) AS ?genericOnly)
WHERE {
  ?r a :Recipe ; :isInDataset ?ds .
  BIND(STRAFTER(STR(?ds), "#dataset_") AS ?dataset)
  BIND(IF(EXISTS { ?u :isIngredientUsageOf ?r ; :usesIngredient ?i .
                   ?i :isDerivedFromVariety ?x }, 1, 0) AS ?v)
  BIND(IF(EXISTS { ?u :isIngredientUsageOf ?r ; :usesIngredient ?i .
                   ?i :hasRiceType ?y }, 1, 0) AS ?t)
  BIND(IF(?v + ?t > 0, 1, 0) AS ?any)
}
GROUP BY ?dataset ORDER BY ?dataset
"""

Q2b = """
# Most used cultivars in the two Italian sources (heritage vs. home cooking).
SELECT ?variety
       (COUNT(DISTINCT ?ra) AS ?accademia)
       (COUNT(DISTINCT ?rg) AS ?giallozafferano)
WHERE {
  ?v a :Variety ; rdfs:label ?variety .
  FILTER(langMatches(lang(?variety), "en"))
  ?rice :isDerivedFromVariety ?v .
  ?u :usesIngredient ?rice ; :isIngredientUsageOf ?r .
  OPTIONAL { ?r :isInDataset data:dataset_accademia . BIND(?r AS ?ra) }
  OPTIONAL { ?r :isInDataset data:dataset_giallozafferano_it . BIND(?r AS ?rg) }
}
GROUP BY ?variety
HAVING (COUNT(DISTINCT ?ra) + COUNT(DISTINCT ?rg) > 0)
ORDER BY DESC(COUNT(DISTINCT ?ra) + COUNT(DISTINCT ?rg))
"""

Q2c = """
# Accademia recipes per region (top 8) and how many of them name a cultivar.
SELECT ?region (COUNT(?r) AS ?recipes) (SUM(?v) AS ?withCultivar)
WHERE {
  ?r :isInDataset data:dataset_accademia ; :hasRegion ?reg .
  ?reg rdfs:label ?region .
  BIND(IF(EXISTS { ?u :isIngredientUsageOf ?r ; :usesIngredient ?i .
                   ?i :isDerivedFromVariety ?x }, 1, 0) AS ?v)
}
GROUP BY ?region ORDER BY DESC(?recipes) LIMIT 8
"""

# ---------------------------------------------------------------------------
# Demo 3. Saying "not known"
# ---------------------------------------------------------------------------
Q3a = """
# Which rice do the "Risotto alla milanese" recipes actually ask for?
SELECT ?title ?dataset ?riceLabel ?variety WHERE {
  ?r a :Recipe ; rdfs:label ?title .
  FILTER(STRSTARTS(LCASE(STR(?title)), "risotto alla milanese"))
  ?r :isInDataset ?ds .
  BIND(STRAFTER(STR(?ds), "#dataset_") AS ?dataset)
  ?u :isIngredientUsageOf ?r .
  ?u :usesIngredient ?rice .
  ?rice a ?c .
  FILTER(?c = :Rice || ?c = :RiceProduct)
  ?rice rdfs:label ?riceLabel .
  OPTIONAL { ?rice :isDerivedFromVariety ?vv . ?vv rdfs:label ?variety
             FILTER(langMatches(lang(?variety), "en")) }
}
ORDER BY ?dataset ?title
"""

Q3b = """
# Is there any stickiness measurement for Carnaroli?
ASK {
  data:RiceCarnaroli :hasPhenotype ?ph .
  ?obs :isObservationOfPhenotype ?ph ; :observesTrait :Stickiness .
}
"""

Q3c = """
# Cultivars with no trait observation at all.
SELECT ?variety WHERE {
  ?v a :Variety ; rdfs:label ?variety .
  FILTER(langMatches(lang(?variety), "en"))
  FILTER NOT EXISTS { ?v :hasPhenotype ?ph . ?obs :isObservationOfPhenotype ?ph }
}
ORDER BY ?variety
"""

# ---------------------------------------------------------------------------
# Demo 4. Provenance and conflicting evidence
# ---------------------------------------------------------------------------
Q4 = """
# Traits for which a cultivar has values from more than one study.
SELECT ?variety ?trait
       (GROUP_CONCAT(CONCAT(STR(?value), " [", ?study, "]"); separator=" | ") AS ?values)
WHERE {
  {
    SELECT ?v ?t WHERE {
      ?v a :Variety ; :hasPhenotype ?ph .
      ?obs :isObservationOfPhenotype ?ph ; :observesTrait ?t ;
           :numericValue ?val ; :fromStudy ?s .
    } GROUP BY ?v ?t HAVING (COUNT(DISTINCT ?s) > 1)
  }
  ?v rdfs:label ?variety ; :hasPhenotype ?ph .
  FILTER(langMatches(lang(?variety), "en"))
  ?obs :isObservationOfPhenotype ?ph ; :observesTrait ?t ;
       :numericValue ?value ; :fromStudy ?st .
  BIND(STRAFTER(STR(?t), "#") AS ?trait)
  BIND(IF(?st = data:study_ente_nazionale_risi, "Ente Risi",
       IF(?st = data:study_zhao2011, "Zhao 2011", "Xie 2015")) AS ?study)
}
GROUP BY ?variety ?trait ORDER BY ?variety ?trait
"""

Q4b = """
# How the Zhao 2011 value for Baldo was matched to the cultivar.
SELECT ?accession ?name ?quality ?notes WHERE {
  data:RiceBaldo :hasPhenotype ?ph .
  ?obs :isObservationOfPhenotype ?ph ; :observesTrait :AmyloseContent ;
       :fromStudy data:study_zhao2011 .
  OPTIONAL { ?obs :matchedAccessionId ?accession }
  OPTIONAL { ?obs :matchedAccessionName ?name }
  OPTIONAL { ?obs :matchQuality ?quality }
  OPTIONAL { ?obs :matchNotes ?notes }
}
"""

# ---------------------------------------------------------------------------
# Demo 5. Definitions fixed by axioms
# ---------------------------------------------------------------------------
Q5a = """
# Rice-derived ingredients that the ontology does NOT count as rice.
SELECT ?label (GROUP_CONCAT(DISTINCT STRAFTER(STR(?type), "#"); separator=", ") AS ?types)
       (COUNT(DISTINCT ?r) AS ?recipes)
WHERE {
  ?i rdfs:label ?label ; a ?type .
  FILTER(REGEX(?label, "rice (vinegar|wine|syrup|milk|bran)|aceto di riso|vino di riso|sake|mirin|chicchi di riso", "i"))
  FILTER(?type IN (:Ingredient, :Rice, :RiceProduct))
  OPTIONAL { ?u :usesIngredient ?i ; :isIngredientUsageOf ?r }
}
GROUP BY ?label ORDER BY DESC(?recipes)
"""

Q5b = """
# Recipes whose ONLY rice is a rice product (flour, starch, leftover risotto).
SELECT ?title ?product WHERE {
  ?r a :Recipe ; rdfs:label ?title .
  FILTER(lang(?title) != "ko")
  ?u :isIngredientUsageOf ?r ; :usesIngredient ?p .
  ?p a :RiceProduct ; rdfs:label ?product .
  FILTER NOT EXISTS { ?u2 :isIngredientUsageOf ?r ; :usesIngredient ?g . ?g a :Rice }
}
ORDER BY ?title
"""

# ---------------------------------------------------------------------------
# Demo 6. Inference and consistency checks
# ---------------------------------------------------------------------------
Q6_count = """
SELECT (COUNT(*) AS ?n) WHERE { ?r :hasIngredient ?i }
"""

Q6_riceproduct = """
SELECT (COUNT(DISTINCT ?x) AS ?n) WHERE { ?x a :Rice }
"""

Q6_check = """
# Consistency check: recipes with no rice (grain or product) among their ingredients.
SELECT (COUNT(?r) AS ?recipesWithoutRice) WHERE {
  ?r a :Recipe .
  FILTER NOT EXISTS {
    ?u :isIngredientUsageOf ?r ; :usesIngredient ?i .
    ?i a ?c .
    FILTER(?c = :Rice || ?c = :RiceProduct)
  }
}
"""

Q6_steps = """
# Consistency check: two steps with the same number in the same recipe
# (would violate owl:hasKey (:isPreparationStepOf :stepNumber)).
SELECT (COUNT(*) AS ?duplicateStepNumbers) WHERE {
  ?s1 :isPreparationStepOf ?r ; :stepNumber ?n .
  ?s2 :isPreparationStepOf ?r ; :stepNumber ?n .
  FILTER(STR(?s1) < STR(?s2))
}
"""


def load_plain():
    g = rdflib.Graph()
    for f in ("rice.0.4.2.ttl", "rice-traits.ttl", "rice-abox.ttl"):
        g.parse(os.path.join(ONTO, f))
    return g


def show(g, query, title):
    print(f"\n### {title}\n")
    res = g.query(PREFIXES + query)
    if res.type == "ASK":
        print(f"ASK -> {res.askAnswer}")
        return
    names = [str(v) for v in res.vars]
    rows = [["" if x is None else str(x) for x in r] for r in res]
    print("| " + " | ".join(names) + " |")
    print("|" + "---|" * len(names))
    for r in rows:
        print("| " + " | ".join(r) + " |")
    print(f"\n({len(rows)} rows)")


def main():
    wanted = {int(a) for a in sys.argv[1:]} or {1, 2, 3, 4, 5, 6}
    g = load_plain()
    print(f"Plain graph: {len(g)} triples")

    if 1 in wanted:
        show(g, Q1, "Demo 1 - cultivars with amylose > 23 %: study, genotype, recipes")
    if 2 in wanted:
        show(g, Q2a, "Demo 2a - rice specification per dataset")
        show(g, Q2b, "Demo 2b - cultivars: Accademia vs GialloZafferano")
        show(g, Q2c, "Demo 2c - Accademia recipes per region")
    if 3 in wanted:
        show(g, Q3a, "Demo 3a - rice in the 'Risotto alla milanese' recipes")
        show(g, Q3b, "Demo 3b - stickiness for Carnaroli?")
        show(g, Q3c, "Demo 3c - cultivars with no trait observation")
    if 4 in wanted:
        show(g, Q4, "Demo 4a - traits with values from more than one study")
        show(g, Q4b, "Demo 4b - how Baldo's Zhao 2011 value was matched")
    if 5 in wanted:
        show(g, Q5a, "Demo 5a - rice-derived ingredients that are not rice")
        show(g, Q5b, "Demo 5b - recipes whose only rice is a rice product")
    if 6 in wanted:
        show(g, Q6_count, "Demo 6a - :hasIngredient triples, plain graph")
        show(g, Q6_riceproduct, "Demo 6b - individuals typed :Rice, plain graph")
        show(g, Q6_check, "Demo 6c - recipes without rice")
        show(g, Q6_steps, "Demo 6d - duplicate step numbers")
        if os.path.exists(INFERRED):
            gi = rdflib.Graph()
            gi.parse(INFERRED)
            print(f"\nInferred graph: {len(gi)} triples")
            show(gi, Q6_count, "Demo 6a - :hasIngredient triples, inferred graph")
            show(gi, Q6_riceproduct, "Demo 6b - individuals typed :Rice, inferred graph")
        else:
            print("\n(rice-abox-inferred.ttl not found: run materialize.py for 6a/6b)")


if __name__ == "__main__":
    main()
