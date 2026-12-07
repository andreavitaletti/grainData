#!/usr/bin/env python3
"""
Materialize OWL 2 RL inferences over the Rice Recipe Ontology with owlrl.

Loads the TBox, the trait vocabulary and the ABox from the parent folder,
computes the OWL 2 RL deductive closure (inverse properties, the hasIngredient
property chain, subclass types such as RiceProduct -> Rice -> Ingredient -> Food,
domains/ranges) and writes the result to rice-abox-inferred.ttl.

owl:hasKey axioms are withheld from the closure and restored afterwards, because
owlrl 7.x implements the hasKey rule incorrectly: it compares every key property
except the last one. For PreparationStep hasKey (isPreparationStepOf stepNumber)
it would declare all steps of a recipe owl:sameAs each other, and since stepNumber
is functional, it would then equate the integers 1 = 2 = ... and spread wrong
values to every xsd:positiveInteger (e.g. servings). The data already satisfies
the key by construction, so no correct inference is lost.

Usage (from this folder):
  .venv/bin/python materialize.py
  .venv/bin/python materialize.py -o other-output.ttl
"""

import argparse
import os
import time

import owlrl
import rdflib
from rdflib import OWL

HERE = os.path.dirname(os.path.abspath(__file__))
ONTO = os.path.dirname(HERE)
INPUTS = ["rice.0.4.2.ttl", "rice-traits.ttl", "rice-abox.ttl"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-o", "--out", default=os.path.join(HERE, "rice-abox-inferred.ttl"))
    args = parser.parse_args()

    g = rdflib.Graph()
    for f in INPUTS:
        g.parse(os.path.join(ONTO, f))
    before = len(g)
    print(f"Loaded {before} triples from {', '.join(INPUTS)}", flush=True)

    # Work around the owlrl hasKey bug (see module docstring)
    has_keys = list(g.triples((None, OWL.hasKey, None)))
    for tr in has_keys:
        g.remove(tr)

    t = time.time()
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)

    for tr in has_keys:
        g.add(tr)
    print(f"OWL 2 RL closure: {len(g)} triples (+{len(g) - before}) in {time.time() - t:.0f}s"
          f" ({len(has_keys)} owl:hasKey axiom(s) withheld from reasoning)", flush=True)

    # Sanity check: no two distinct named individuals should have been merged
    merged = sum(1 for a, b in g.subject_objects(OWL.sameAs) if a != b and isinstance(a, rdflib.URIRef))
    print(f"Non-reflexive owl:sameAs between IRIs: {merged}", flush=True)

    g.serialize(args.out, format="turtle")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
