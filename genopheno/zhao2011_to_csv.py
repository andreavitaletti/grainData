#!/usr/bin/env python3
"""
Build zhao2011_phenotypes.csv from the two supplementary XLS files of
Zhao K. et al. 2011, Nature Communications (doi:10.1038/ncomms1467):

  41467_2011_BFncomms1467_MOESM476_ESM.xls  Supplementary Data 1: accessions
                                            (name, country, subpopulation, PCs)
  phenotypes.xls                            Supplementary Data 3: the 34 traits

The two tables are joined on the NSFTV ID. The output has one row per
accession with its name, country, subpopulation and all 34 traits, including
two that RiceVarMap does not show: Pericarp color and Protein content.

Requires LibreOffice (`soffice`) to read the old .xls format; otherwise only
the Python standard library is used.

Usage:  python3 zhao2011_to_csv.py [-o zhao2011_phenotypes.csv]
"""
import argparse
import csv
import glob
import os
import shutil
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ACCESSIONS_XLS = os.path.join(HERE, "41467_2011_BFncomms1467_MOESM476_ESM.xls")
PHENOTYPES_XLS = os.path.join(HERE, "phenotypes.xls")
SUBPOP = {"TEJ": "Temperate Japonica", "TRJ": "Tropical Japonica", "IND": "Indica",
          "AUS": "Aus", "AROMATIC": "Aromatic", "ADMIX": "Admixed"}


def xls_to_rows(path, tmp):
    """Convert the first sheet of an .xls file to CSV with LibreOffice and read it."""
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise SystemExit("LibreOffice (soffice) is needed to read .xls files.")
    subprocess.run([soffice, "--headless", "--convert-to", "csv", "--outdir", tmp, path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    stem = os.path.splitext(os.path.basename(path))[0]
    out = glob.glob(os.path.join(tmp, stem + "*.csv"))
    if not out:
        raise SystemExit(f"Conversion of {path} failed.")
    with open(out[0], newline="", encoding="utf-8", errors="replace") as f:
        return list(csv.reader(f))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-o", "--out", default=os.path.join(HERE, "zhao2011_phenotypes.csv"))
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        acc_rows = xls_to_rows(ACCESSIONS_XLS, tmp)
        phe_rows = xls_to_rows(PHENOTYPES_XLS, tmp)

    # Row 0 is a title, row 1 the header; trailing rows of the accession sheet are notes.
    acc_head = acc_rows[1]
    acc = {}
    for r in acc_rows[2:]:
        rec = dict(zip(acc_head, r))
        if rec.get("NSFTV.ID", "").strip().isdigit():
            acc[rec["NSFTV.ID"].strip()] = rec

    phe_head = [h.strip() for h in phe_rows[1]]
    traits = phe_head[2:]  # after HybID, NSFTVID
    out_rows, missing = [], 0
    for r in phe_rows[2:]:
        if len(r) < 2 or not r[1].strip():
            continue
        rec = dict(zip(phe_head, r))
        nid = rec["NSFTVID"].strip()
        a = acc.get(nid)
        if a is None:
            missing += 1
            a = {}
        row = {"nsftv_id": nid,
               "accession_name": a.get("Accession.Name", ""),
               "country": a.get("Country.of.origin", ""),
               "subpopulation": SUBPOP.get(a.get("Sub-population", ""), a.get("Sub-population", "")),
               "gsor_id": a.get("GSOR ID", ""),
               "irgc_id": a.get("IRGC ID", "")}
        for t in traits:
            v = rec.get(t, "").strip()
            row[t] = "" if v == "NA" else v
        out_rows.append(row)

    fields = ["nsftv_id", "accession_name", "country", "subpopulation", "gsor_id", "irgc_id"] + traits
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out_rows)
    print(f"Wrote {args.out}: {len(out_rows)} accessions x {len(traits)} traits"
          + (f" ({missing} without accession metadata)" if missing else ""))


if __name__ == "__main__":
    main()
