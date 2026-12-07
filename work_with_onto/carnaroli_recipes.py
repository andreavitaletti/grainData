#!/usr/bin/env python3
"""
List all recipes that use Carnaroli rice.

Works on the plain ABox (no reasoning needed), or on the materialized graph
produced by materialize.py (pass --inferred), where the direct
:hasIngredient link is also available.

Usage (from this folder):
  .venv/bin/python carnaroli_recipes.py
  .venv/bin/python carnaroli_recipes.py --inferred
  .venv/bin/python carnaroli_recipes.py --csv carnaroli.csv
"""

import argparse
import csv
import os

import rdflib

HERE = os.path.dirname(os.path.abspath(__file__))
ONTO = os.path.dirname(HERE)

# Plain mode: recipe -> usage -> rice ingredient -> variety (only stored link directions)
QUERY_PLAIN = """
PREFIX :     <http://example.com/rice#>
PREFIX data: <http://example.com/rice/data#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?recipe ?title ?dataset ?qty ?unit ?raw ?url WHERE {
  ?usage :usesIngredient ?rice ;
         :isIngredientUsageOf ?recipe .
  ?rice :isDerivedFromVariety data:RiceCarnaroli .
  ?recipe rdfs:label ?title .
  FILTER(lang(?title) != "ko")                       # Korean recipes also have a @ko title
  OPTIONAL { ?recipe :isInDataset/rdfs:label ?dataset }
  OPTIONAL { ?recipe :sourceURL ?url }
  OPTIONAL { ?usage :hasQuantity ?qty }
  OPTIONAL { ?usage :hasUnit ?u .                    # units have @en and @it labels: keep @en
             ?u rdfs:label ?unit FILTER(langMatches(lang(?unit), "en")) }
  OPTIONAL { ?usage :rawQuantityText ?raw }
}
ORDER BY LCASE(STR(?title))
"""

# Inferred mode: the property chain gives the direct Recipe -> Ingredient link
QUERY_INFERRED = """
PREFIX :     <http://example.com/rice#>
PREFIX data: <http://example.com/rice/data#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?recipe ?title ?url WHERE {
  ?recipe :hasIngredient ?rice ;
          rdfs:label ?title .
  FILTER(lang(?title) != "ko")
  ?rice :isDerivedFromVariety data:RiceCarnaroli .
  OPTIONAL { ?recipe :sourceURL ?url }
}
ORDER BY LCASE(STR(?title))
"""


def fmt_qty(row) -> str:
    if row.qty is not None:
        unit = f" {row.unit}" if row.unit is not None else ""
        return f"{row.qty}{unit}"
    return str(row.raw) if row.raw is not None else ""


def main() -> None:
    parser = argparse.ArgumentParser(description="List all recipes that use Carnaroli rice.")
    parser.add_argument("--inferred", action="store_true", help="query rice-abox-inferred.ttl (from materialize.py)")
    parser.add_argument("--csv", help="also write the results to this CSV file")
    args = parser.parse_args()

    g = rdflib.Graph()
    if args.inferred:
        g.parse(os.path.join(HERE, "rice-abox-inferred.ttl"))
        query = QUERY_INFERRED
    else:
        g.parse(os.path.join(ONTO, "rice-abox.ttl"))
        query = QUERY_PLAIN

    rows = list(g.query(query))
    recipes = {r.recipe for r in rows}
    print(f"{len(recipes)} recipes use Carnaroli rice\n")
    for r in rows:
        qty = "" if args.inferred else fmt_qty(r)
        line = f"- {r.title}"
        if qty:
            line += f"  [{qty}]"
        if not args.inferred and r.dataset is not None:
            line += f"  ({r.dataset})"
        print(line)
        if r.url is not None:
            print(f"    {r.url}")

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([str(v) for v in rows[0].labels] if rows else [])
            for r in rows:
                w.writerow(["" if v is None else str(v) for v in r])
        print(f"\nWrote {args.csv}")


if __name__ == "__main__":
    main()
