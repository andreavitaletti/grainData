#!/usr/bin/env python3
"""
Search the RiceVarMap v3 genotype collection (4,726 accessions with SNP/INDEL genotypes) for the rice
cultivars of the ontology, and save every hit to CSV.

Uses the documented API endpoint  GET https://ricevarmap.ncpgr.cn/v3/api/cultivars?q=<text>
(search over cultivar ID, name, subpopulation or location). Names with spaces are also searched with "_",
which is how RiceVarMap writes them (e.g. "Rosa_Marchetti"). All Italian accessions are saved too
(query "Italy"), to make it easy to spot matches under a different spelling.

The hits are candidates, not matches: which accession corresponds to which ontology cultivar is decided by
hand in extract_cultivar_phenotypes.py (MATCHES) and in cultivar_genotype_phenotype.csv.

Usage:  python3 ricevarmap_cultivar_search.py [-o ricevarmap_cultivar_search.csv]
Standard library only.
"""
import argparse
import csv
import json
import os
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://ricevarmap.ncpgr.cn/v3/api/cultivars"
# names of the cultivars in the ontology (lexicon_ingredients.txt, cultivar=1)
NAMES = ["Arborio", "Argo", "Augusto", "Baldo", "Balilla", "Basmati", "Bomba", "CRLB1", "CRW3", "Carnaroli",
         "Castelmochi", "Gladio", "Jasmine", "Loto", "Nishiki", "Ribe", "RIS RUS", "Roma", "Rosa Marchetti",
         "Samba", "Sant'Andrea", "Sant Andrea", "Selenio", "Thaibonnet", "Ulisse", "Venere", "Vialone",
         "Vialone Nano", "Volano", "Yume"]


def search(q, limit=200):
    url = f"{API}?q={urllib.parse.quote(q)}&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "ricevarmap-cultivar-search/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.load(r)
    return d["data"]["cultivars"] if d.get("ok") else []


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-o", "--out", default=os.path.join(HERE, "ricevarmap_cultivar_search.csv"))
    args = ap.parse_args()
    rows, seen = [], set()
    queries = []
    for n in NAMES:
        queries.append((n, n))
        if " " in n:
            queries.append((n, n.replace(" ", "_")))
    queries.append(("(all Italian accessions)", "Italy"))
    for name, q in queries:
        for c in search(q):
            key = (name, c["id_name"])
            if key not in seen:
                seen.add(key)
                rows.append({"query_name": name, "query": q, "id_name": c["id_name"], "name": c["name"],
                             "subpopulation": c["subpopulation"], "location": c["location"],
                             "url": f"{API}?q={urllib.parse.quote(c['id_name'])}"})
        time.sleep(0.5)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {args.out}: {len(rows)} hits")


if __name__ == "__main__":
    main()
