#!/usr/bin/env python3
"""
Aggregate phenotypes of the rice TYPES used in the Korean recipes (DECISIONI 9.12, option A).

The Korean recipes never name a cultivar, only a grain type ("short-grain rice", "glutinous rice"). So instead of
a cultivar phenotype, each type gets an aggregate phenotype: median, minimum and maximum of each grain trait over
the Korean accessions of Zhao et al. 2011 (zhao2011_phenotypes.csv) that belong to that type.

Groups (from the accessions' country, subpopulation and amylose):
  RiceShortGrain  Korean temperate japonica accessions, non-waxy (amylose >= 5%)
  RiceGlutinous   Korean accessions that are waxy (amylose < 5%), any japonica or admixed subpopulation
Indica accessions are excluded: Korean table rice is japonica. Only quantitative traits are aggregated
(binary traits such as pericarp colour or awn presence are not).

Output: rice_type_phenotypes_korea.csv (long format, one row per type and trait), read by
../ontology/build_ontology.py. Standard library only.

Usage:  python3 extract_type_phenotypes_korea.py
"""
import csv
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "zhao2011_phenotypes.csv")
OUT = os.path.join(HERE, "rice_type_phenotypes_korea.csv")
KOREA = {"Korea", "South Korea", "North Korea", "Republic of Korea"}
WAXY_MAX = 5.0  # % amylose

# (trait in Zhao 2011, trait id in the ontology, unit) - same ids as extract_cultivar_phenotypes.py
TRAITS = [
    ("Amylose content", "AmyloseContent", "%"),
    ("Protein content", "ProteinContent", "%"),
    ("Alkali spreading value", "AlkaliSpreadingValue", ""),
    ("Seed length", "PaddyGrainLength", "mm"),
    ("Seed width", "PaddyGrainWidth", "mm"),
    ("Seed length/width ratio", "PaddyGrainLengthWidthRatio", ""),
    ("Brown rice seed length", "BrownRiceLength", "mm"),
    ("Brown rice seed width", "BrownRiceWidth", "mm"),
    ("Brown rice length/width ratio", "BrownRiceLengthWidthRatio", ""),
    ("Brown rice surface area", "BrownRiceSurfaceArea", ""),
    ("Brown rice volume", "BrownRiceVolume", ""),
]

GROUPS = {
    "RiceShortGrain": ("Korean temperate japonica accessions, non-waxy (amylose >= 5%), Zhao et al. 2011",
                       lambda r, amy: r["subpopulation"] == "Temperate Japonica" and amy is not None and amy >= WAXY_MAX),
    "RiceGlutinous": ("Korean waxy accessions (amylose < 5%), Zhao et al. 2011",
                      lambda r, amy: r["subpopulation"] != "Indica" and amy is not None and amy < WAXY_MAX),
}

FIELDS = ["type_id", "study", "study_label", "study_uri", "population", "accessions", "trait_id", "trait_in_source",
          "n", "median", "min", "max", "unit"]


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def main():
    with open(SRC, encoding="utf-8") as f:
        korean = [r for r in csv.DictReader(f) if r["country"] in KOREA]
    rows = []
    for type_id, (population, test) in GROUPS.items():
        members = [r for r in korean if test(r, num(r["Amylose content"]))]
        accessions = "; ".join(f"NSFTV {r['nsftv_id']} {r['accession_name']}" for r in members)
        for src_trait, tid, unit in TRAITS:
            vals = [v for v in (num(r[src_trait]) for r in members) if v is not None]
            if not vals:
                continue
            rows.append(dict(type_id=type_id, study="zhao2011",
                             study_label="Zhao et al. 2011, Nature Communications, Supplementary Data 3 "
                                         "(file genopheno/zhao2011_phenotypes.csv)",
                             study_uri="https://doi.org/10.1038/ncomms1467", population=population,
                             accessions=accessions, trait_id=tid, trait_in_source=src_trait, n=len(vals),
                             median=round(statistics.median(vals), 4), min=round(min(vals), 4),
                             max=round(max(vals), 4), unit=unit))
        print(f"{type_id}: {len(members)} accessions ({accessions})")
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {OUT}: {len(rows)} rows")


if __name__ == "__main__":
    main()
