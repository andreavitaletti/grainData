#!/usr/bin/env python3
"""
Extract the phenotypes of the ontology's rice cultivars from the RiceVarMap / Zhao 2011 files in this folder
and write them, in long format, to cultivar_phenotypes_ricevarmap.csv (same folder), which ../ontology/build_ontology.py reads.

Which accession corresponds to which ontology cultivar is decided by hand in MATCHES below (exact name match,
checked against country and subpopulation). Name-alikes that are a different variety are listed in
NOT_MATCHED and are not used.

Only grain and quality traits are kept (TRAITS); the agronomic traits of Zhao 2011 (flowering time, plant
height, panicle, resistance) are left out. Values are copied unchanged.

Usage:  python3 extract_cultivar_phenotypes.py
Standard library only.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cultivar_phenotypes_ricevarmap.csv")

STUDIES = {
    "zhao2011": dict(file="zhao2011_phenotypes.csv",
                     label="Zhao et al. 2011, Nature Communications, Supplementary Data 3 "
                           "(file genopheno/zhao2011_phenotypes.csv)",
                     uri="https://doi.org/10.1038/ncomms1467"),
    "xie2015": dict(file="grain_quality_Japonica_All_long.csv",
                    label="RiceVarMap v3, Phenotype > Quality, Xie et al. 2015 PNAS, population Japonica All "
                          "(file genopheno/grain_quality_Japonica_All_long.csv)",
                    uri="https://ricevarmap.ncpgr.cn/v3/phenos/?module=phenotype"),
}

# (cultivar_id in the ontology, study, accession id in the study, match quality, notes)
MATCHES = [
    ("RiceBaldo", "zhao2011", "264", "exact",
     "Accessione 'Baldo', Italia, sottopopolazione Admixed"),
    ("RiceBalilla", "xie2015", "C150", "exact",
     "Accessione RiceVarMap C150 'Balilla', Italia, temperate japonica"),
    ("RiceBasmati", "zhao2011", "12", "representative",
     "Accessione 'Basmati', Pakistan, sottopopolazione Aromatic. Basmati e' un gruppo di varieta': "
     "l'accessione e' un rappresentante, non 'il' Basmati. Esclusa 'Basmati 217' (India), classificata "
     "Tropical Japonica, anomala per un Basmati"),
]

NOT_MATCHED = {
    "Vialone (Zhao 2011, NSFTV 265)": "varieta' antica, genitore del Vialone Nano, non la stessa varieta'",
    "Jasmine85 (Zhao 2011, NSFTV 620)": "varieta' statunitense, non il Jasmine thailandese (Hom Mali)",
    "'... Nishiki' (Yano 2016: Hattan Nishiki, Yamada Nishiki...)": "varieta' giapponesi diverse; il Nishiki "
                                                                   "delle ricette e' un marchio di riso da sushi",
    "'... no Yume' (Yano 2016)": "varieta' giapponesi diverse da Yume",
    "Romanica (Zhao 2011)": "varieta' ungherese, non Roma",
}

# (trait in the source, trait id in the ontology, unit) - unit empty when the source does not state it
TRAITS = {
    "zhao2011": [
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
        ("Pericarp color", "PericarpColor", ""),
        ("Seed color", "SeedColor", ""),
        ("Awn presence", "AwnPresence", ""),
    ],
    "xie2015": [
        ("Grain weight", "GrainWeightXie2015", ""),
        ("Grain Length (mm)", "GrainLengthXie2015", "mm"),
        ("Grain Width (mm)", "GrainWidthXie2015", "mm"),
        ("Grain thickness", "GrainThicknessXie2015", ""),
        ("Spikelet length", "SpikeletLength", ""),
        ("Awn Length (cm)", "AwnLength", "cm"),
    ],
}

FIELDS = ["cultivar_id", "study", "study_label", "study_uri", "accession_id", "accession_name", "country",
          "subpopulation", "match", "match_notes", "trait_in_source", "trait_id", "value", "unit"]


def load_zhao():
    with open(os.path.join(HERE, STUDIES["zhao2011"]["file"]), encoding="utf-8") as f:
        return {r["nsftv_id"]: r for r in csv.DictReader(f)}


def load_xie():
    out = {}
    with open(os.path.join(HERE, STUDIES["xie2015"]["file"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["source"].startswith("Xie et al. 2015"):
                out.setdefault(r["cultivar_id"], {"name": r["cultivar_name"], "subpop": r["subpopulation"]})
                out[r["cultivar_id"]][r["trait"]] = r["value"]
    return out


def main():
    zhao, xie = load_zhao(), load_xie()
    rows = []
    for cid, study, acc, match, notes in MATCHES:
        st = STUDIES[study]
        if study == "zhao2011":
            rec = zhao[acc]
            name, country, subpop = rec["accession_name"], rec["country"], rec["subpopulation"]
        else:
            rec = xie[acc]
            name, country, subpop = rec["name"], "", rec["subpop"]
        for src_trait, tid, unit in TRAITS[study]:
            v = (rec.get(src_trait) or "").strip()
            if not v:
                continue
            rows.append(dict(cultivar_id=cid, study=study, study_label=st["label"], study_uri=st["uri"],
                             accession_id=acc, accession_name=name, country=country, subpopulation=subpop,
                             match=match, match_notes=notes, trait_in_source=src_trait, trait_id=tid,
                             value=v, unit=unit))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {os.path.normpath(OUT)}: {len(rows)} values for {len(MATCHES)} accessions")


if __name__ == "__main__":
    main()
