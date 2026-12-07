#!/usr/bin/env python3
"""
Download every phenotype ("quality") available for a given population from
RiceVarMap v3:  https://ricevarmap.ncpgr.cn/v3/phenos/?module=phenotype

There is no REST endpoint for phenotypes, so this script does what the web
form does: it POSTs (trait, population) pairs and parses the HTML result table.

Each category on the page (default: "grain_quality", labelled "Quality") has
two kinds of traits:
  * legacy traits  (e.g. Grain_length), from Xie et al. 2015 PNAS, available
    for the populations: All, Indica All, Japonica All, Aus
  * catalog traits (e.g. "Amylose Content (%)"), each with its own analyses
    labelled "Study | Population [| Location | Year]",
    e.g. "Li et al., 2020 | Japonica All | Wuchang | 2015"

The population you give is matched against the legacy population names and
against the "Population" field of every catalog analysis (or against the full
label, if you pass that instead).

Usage examples
  python3 download_qualities.py --list                       # show populations
  python3 download_qualities.py "Japonica All"
  python3 download_qualities.py Aus -o aus_quality
  python3 download_qualities.py "F1 hybrids" --category panicle_yield
  python3 download_qualities.py "Japonica All" --study "Li et al., 2020"

Outputs (prefix set with -o):
  <prefix>_long.csv : one row per (cultivar, trait/analysis, value)
  <prefix>_wide.csv : one row per cultivar, one column per trait/analysis
Only the Python standard library is required.
"""
import argparse
import csv
import html
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import OrderedDict
from html.parser import HTMLParser
from http.cookiejar import CookieJar

URL = "https://ricevarmap.ncpgr.cn/v3/phenos/?module=phenotype"
# attribute values may contain '>' (e.g. data-content="Wang <i>et al.</i>"), so match quoted attrs
OPTION_RE = re.compile(r'<option value="([^"]+)"((?:\s+[\w-]+(?:="[^"]*")?)*)\s*>([^<]*)</option>', re.S)
CATEGORIES = ["growth_architecture", "panicle_yield", "grain_quality", "resistance"]


# --------------------------------------------------------------------------- HTTP
class Client:
    def __init__(self, delay=0.5):
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(CookieJar()))
        self.opener.addheaders = [("User-Agent", "Mozilla/5.0 (phenotype-downloader)")]
        self.delay = delay

    def get(self):
        with self.opener.open(URL, timeout=120) as r:
            return r.read().decode("utf-8", "replace")

    def post(self, fields):
        data = urllib.parse.urlencode(fields).encode()
        req = urllib.request.Request(URL, data=data, headers={"Referer": URL})
        time.sleep(self.delay)
        with self.opener.open(req, timeout=300) as r:
            return r.read().decode("utf-8", "replace")


# ----------------------------------------------------------------- form parsing
def parse_form(page, category):
    """Return hidden fields, trait list and analysis list for one category form."""
    m = re.search(r'<form[^>]*id="phenotype-search-form-%s".*?</form>' % category, page, re.S)
    if not m:
        sys.exit(f"Category '{category}' not found on the page.")
    form = m.group(0)

    hidden = dict(re.findall(r"<input type=['\"]hidden['\"] name=['\"]([^'\"]+)['\"]\s+"
                             r"value=['\"]([^'\"]*)['\"]", form, re.S))

    trait_sel = re.search(r'name="ph_name".*?</select>', form, re.S).group(0)
    pop_sel = re.search(r'name="pop".*?</select>', form, re.S).group(0)

    traits = []  # (value, label, kind)
    for val, attrs, label in re.findall(OPTION_RE,
                                        trait_sel):
        kind = "legacy" if "data-legacy-trait" in attrs else "catalog"
        traits.append((html.unescape(val), html.unescape(label.strip()), kind))

    legacy_pops, analyses = [], []
    for val, attrs, label in re.findall(OPTION_RE,
                                        pop_sel):
        val, label = html.unescape(val), html.unescape(label.strip())
        if "data-legacy-option" in attrs:
            legacy_pops.append((val, label))
        else:
            tv = re.search(r'data-trait-value="([^"]+)"', attrs)
            parts = [p.strip() for p in label.split("|")]
            analyses.append({"value": val, "trait": html.unescape(tv.group(1)),
                             "label": label, "study": parts[0],
                             "population": parts[1] if len(parts) > 1 else ""})
    return hidden, traits, legacy_pops, analyses


# --------------------------------------------------------------- result parsing
class TableParser(HTMLParser):
    """Collect rows of <table id="phenos_table"> / <table id="catalog_phenos_table">."""

    def __init__(self):
        super().__init__()
        self.in_table = self.in_cell = False
        self.header, self.rows, self.row, self.cell = [], [], None, ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "table" and a.get("id") in ("phenos_table", "catalog_phenos_table"):
            self.in_table = True
        elif self.in_table and tag == "tr":
            self.row = []
        elif self.in_table and tag in ("td", "th"):
            self.in_cell, self.cell = True, ""

    def handle_endtag(self, tag):
        if not self.in_table:
            return
        if tag in ("td", "th"):
            self.in_cell = False
            self.row.append(self.cell.strip())
        elif tag == "tr" and self.row is not None:
            if not self.header:
                self.header = self.row
            else:
                self.rows.append(self.row)
            self.row = None
        elif tag == "table":
            self.in_table = False

    def handle_data(self, data):
        if self.in_cell:
            self.cell += data


def fetch(client, hidden, trait, pop):
    fields = dict(hidden)
    fields.update({"ph_name": trait, "pop": pop})
    page = client.post(fields)
    err = re.search(r'alert-danger">\s*<h4>([^<]+)</h4>', page)
    if err:
        raise RuntimeError(err.group(1).strip())
    p = TableParser()
    p.feed(page)
    return p.header, p.rows


# ------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("population", nargs="?",
                    help='e.g. "Japonica All", "Indica All", "Aus", "All", "F1 hybrids", '
                         'or a full analysis label')
    ap.add_argument("--category", default="grain_quality", choices=CATEGORIES)
    ap.add_argument("--study", help='only analyses whose study contains this, e.g. "Li et al., 2020"')
    ap.add_argument("--no-legacy", action="store_true", help="skip Xie et al. 2015 legacy traits")
    ap.add_argument("--no-catalog", action="store_true", help="skip catalog (rvm3) traits")
    ap.add_argument("--list", action="store_true", help="list populations and exit")
    ap.add_argument("-o", "--out", help="output prefix (default: derived from population)")
    ap.add_argument("--delay", type=float, default=0.5, help="seconds between requests")
    args = ap.parse_args()

    client = Client(args.delay)
    page = client.get()
    hidden, traits, legacy_pops, analyses = parse_form(page, args.category)
    trait_label = {v: l for v, l, _ in traits}

    if args.list or not args.population:
        print(f"Category: {args.category}")
        print("Legacy populations (Xie et al. 2015):", ", ".join(v for v, _ in legacy_pops))
        print("Catalog populations (count of analyses):")
        counts = OrderedDict()
        for a in analyses:
            counts[a["population"]] = counts.get(a["population"], 0) + 1
        for p, n in counts.items():
            studies = sorted({a["study"] for a in analyses if a["population"] == p})
            print(f"  {p!r}: {n}  (studies: {'; '.join(studies)})")
        return

    pop = args.population.strip()
    jobs = []  # (trait value, pop value, column name, source label)

    if not args.no_legacy and pop in {v for v, _ in legacy_pops}:
        if not args.study or args.study.lower() in "xie et al. 2015, pnas":
            for v, label, kind in traits:
                if kind == "legacy":
                    jobs.append((v, pop, label, f"Xie et al. 2015, PNAS | {pop}"))

    if not args.no_catalog:
        for a in analyses:
            if pop not in (a["population"], a["label"]):
                continue
            if args.study and args.study.lower() not in a["study"].lower():
                continue
            extra = " | ".join(p.strip() for p in a["label"].split("|")[2:])
            col = f"{trait_label.get(a['trait'], a['trait'])} [{a['study']}" + \
                  (f" | {extra}]" if extra else "]")
            jobs.append((a["trait"], a["value"], col, a["label"]))

    if not jobs:
        legacy_ok = pop in {v for v, _ in legacy_pops}
        studies = sorted({a["study"] for a in analyses if pop in (a["population"], a["label"])})
        if legacy_ok:
            studies.insert(0, "Xie et al. 2015, PNAS")
        if args.study and studies:
            sys.exit(f"No study matching {args.study!r} for population {pop!r} in "
                     f"{args.category}. Available studies: {'; '.join(studies)}")
        sys.exit(f"No traits found for population {pop!r} in {args.category}. "
                 f"Use --list to see valid populations.")

    print(f"{len(jobs)} trait/analysis queries for population {pop!r} ({args.category})")
    long_rows, wide, columns = [], OrderedDict(), []
    for i, (trait, popval, col, source) in enumerate(jobs, 1):
        try:
            header, rows = fetch(client, hidden, trait, popval)
        except Exception as e:  # keep going on single failures
            print(f"  [{i}/{len(jobs)}] {col}: ERROR {e}")
            continue
        print(f"  [{i}/{len(jobs)}] {col}: {len(rows)} cultivars")
        if not rows:
            continue
        columns.append(col)
        for r in rows:
            name, cid, subpop, value = (r + [""] * 4)[:4]
            long_rows.append({"cultivar_id": cid, "cultivar_name": name,
                              "subpopulation": subpop, "trait": trait_label.get(trait, trait),
                              "source": source, "column": col, "value": value})
            rec = wide.setdefault(cid, {"cultivar_id": cid, "cultivar_name": name,
                                        "subpopulation": subpop})
            rec[col] = value

    prefix = args.out or re.sub(r"[^\w]+", "_", f"{args.category}_{pop}").strip("_")
    with open(f"{prefix}_long.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["cultivar_id", "cultivar_name", "subpopulation",
                                          "trait", "source", "column", "value"])
        w.writeheader()
        w.writerows(long_rows)
    with open(f"{prefix}_wide.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["cultivar_id", "cultivar_name", "subpopulation"] + columns)
        w.writeheader()
        w.writerows(wide.values())
    print(f"Wrote {prefix}_long.csv ({len(long_rows)} rows) and "
          f"{prefix}_wide.csv ({len(wide)} cultivars x {len(columns)} traits)")


if __name__ == "__main__":
    main()
