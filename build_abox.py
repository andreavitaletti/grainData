#!/usr/bin/env python3
"""
Generate the Rice Recipe Ontology ABox (`rice-abox.ttl`) from `genopheno/` and `recipes/`.

Reads:
  - genopheno/cultivar_genotype_phenotype.csv
  - genopheno/cultivar_phenotypes_ricevarmap.csv
  - genopheno/rice_type_phenotypes_korea.csv
  - genopheno/ncbi_carnaroli_vialone_nano.csv
  - recipes/giallozafferano/ricette_riso.json (and optionally ricette_riso_non_italiane.json)
  - recipes/AccademiaItalianaDellaCucina/ricette_riso.json
  - recipes/kfoodarchive/rice_recipes_kfoodarchive.json
  - recipes/mykoreankitchen/rice_recipes_mykoreankitchen.json

Outputs:
  - rice-abox.ttl (importing <http://example.com/rice> and <http://example.com/rice-traits>)

Usage:
  python3 build_abox.py
  python3 build_abox.py --include-non-italian -o rice-abox.ttl
"""

import argparse
import csv
import hashlib
import json
import os
import re
import unicodedata
from decimal import Decimal, InvalidOperation
from typing import Dict, List, Optional, Tuple

from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef, XSD

HERE = os.path.dirname(os.path.abspath(__file__))

RICE = Namespace("http://example.com/rice#")
DATA = Namespace("http://example.com/rice/data#")

# Ente Nazionale Risi columns in cultivar_genotype_phenotype.csv -> (Trait local name, unit key)
ENTE_RISI_TRAITS: List[Tuple[str, str, str]] = [
    ("grain_length_mm", "GrainLength", "mm"),
    ("grain_width_mm", "GrainWidth", "mm"),
    ("length_width_ratio", "LengthWidthRatio", ""),
    ("crystallinity_pct", "Crystallinity", "%"),
    ("amylose_pct", "AmyloseContent", "%"),
    ("consistency_kg_cm2", "Consistency", "kg/cm2"),
    ("stickiness_g_cm", "Stickiness", "g*cm"),
]

# Normalized unit keys -> (IRI slug, English label, Italian label)
UNIT_DEFS: Dict[str, Tuple[str, str, str]] = {
    "%": ("unit_percent", "percent", "percento"),
    "mm": ("unit_mm", "millimeter", "millimetro"),
    "cm": ("unit_cm", "centimeter", "centimetro"),
    "kg/cm2": ("unit_kg_cm2", "kilogram per square centimeter", "chilogrammo per centimetro quadrato"),
    "g*cm": ("unit_g_cm", "gram-centimeter", "grammo-centimetro"),
    "g": ("unit_g", "gram", "grammo"),
    "kg": ("unit_kg", "kilogram", "chilogrammo"),
    "mg": ("unit_mg", "milligram", "milligrammo"),
    "ml": ("unit_ml", "milliliter", "millilitro"),
    "l": ("unit_l", "liter", "litro"),
    "dl": ("unit_dl", "deciliter", "decilitro"),
    "cl": ("unit_cl", "centiliter", "centilitro"),
    "tbsp": ("unit_tbsp", "tablespoon", "cucchiaio"),
    "tsp": ("unit_tsp", "teaspoon", "cucchiaino"),
    "cup": ("unit_cup", "cup", "tazza"),
    "bowl": ("unit_bowl", "bowl", "ciotola"),
    "oz": ("unit_oz", "ounce", "oncia"),
    "lb": ("unit_lb", "pound", "libbra"),
    "piece": ("unit_piece", "piece", "pezzo"),
    "clove": ("unit_clove", "clove", "spicchio"),
    "pinch": ("unit_pinch", "pinch", "pizzico"),
    "bunch": ("unit_bunch", "bunch", "mazzo"),
    "packet": ("unit_packet", "packet", "bustina"),
    "leaf": ("unit_leaf", "leaf", "foglia"),
    "slice": ("unit_slice", "slice", "fetta"),
}

UNIT_ALIASES: Dict[str, str] = {
    "%": "%",
    "mm": "mm",
    "cm": "cm",
    "g": "g",
    "gr": "g",
    "gram": "g",
    "grams": "g",
    "grammo": "g",
    "grammi": "g",
    "kg": "kg",
    "mg": "mg",
    "ml": "ml",
    "l": "l",
    "lt": "l",
    "litro": "l",
    "litri": "l",
    "dl": "dl",
    "cl": "cl",
    "tbsp": "tbsp",
    "cucchiaio": "tbsp",
    "cucchiai": "tbsp",
    "tsp": "tsp",
    "cucchiaino": "tsp",
    "cucchiaini": "tsp",
    "cup": "cup",
    "cups": "cup",
    "tazza": "cup",
    "tazze": "cup",
    "bowl": "bowl",
    "bowls": "bowl",
    "oz": "oz",
    "ounce": "oz",
    "ounces": "oz",
    "lb": "lb",
    "lbs": "lb",
    "pound": "lb",
    "pounds": "lb",
    "piece": "piece",
    "pieces": "piece",
    "pezzo": "piece",
    "pezzi": "piece",
    "clove": "clove",
    "cloves": "clove",
    "spicchio": "clove",
    "spicchi": "clove",
    "pinch": "pinch",
    "pizzico": "pinch",
    "bunch": "bunch",
    "mazzo": "bunch",
    "mazzetto": "bunch",
    "bustina": "packet",
    "bustine": "packet",
    "packet": "packet",
    "foglia": "leaf",
    "foglie": "leaf",
    "leaf": "leaf",
    "leaves": "leaf",
    "slice": "slice",
    "slices": "slice",
    "fetta": "slice",
    "fette": "slice",
}

# Rice-derived condiments/beverages and false friends: typed as plain :Ingredient,
# they do NOT make a recipe a rice recipe (e.g. "pastina tipo chicchi di riso" is pasta).
NON_RICE_DERIVATIVE_PATTERNS = [
    "aceto di riso",
    "latte di riso",
    "olio di riso",
    "rice wine",
    "rice vinegar",
    "rice syrup",
    "rice milk",
    "chicchi di riso",
]

# Substantive rice products (milled/processed rice) -> :RiceProduct (⊑ :Rice)
RICE_PRODUCT_PATTERNS = [
    "farina di riso",
    "amido di riso",
    "carta di riso",
    "crema di riso",
    "rice flour",
    "rice starch",
    "rice paper",
    "rice cake",
    "rice noodle",
]

# Prepared rice dishes reused as an ingredient (e.g. leftover risotto) -> :RiceProduct
PREPARED_RICE_DISH_RE = re.compile(r"\brisott[oi]\b")

# Manual corrections to source data, keyed by recipe URL: extra ingredient lines to append.
ACCADEMIA_INGREDIENT_FIXES: Dict[str, List[str]] = {
    # The source omits rice from the ingredient list, although the process says
    # "Cuocere il riso nel sugo". Quantity is not given in the source.
    "https://www.accademiaitalianadellacucina.it/ricette/ricetta/risotto-alla-gallurese": ["riso"],
}

# Cultivar matching patterns (lowercase substring -> cultivar_id)
CULTIVAR_KEYWORDS: List[Tuple[str, str]] = [
    ("vialone nano", "RiceVialoneNano"),
    ("rosa marchetti", "RiceRosaMarchetti"),
    ("sant'andrea", "RiceSantAndrea"),
    ("sant’andrea", "RiceSantAndrea"),
    ("sant andrea", "RiceSantAndrea"),
    ("carnaroli", "RiceCarnaroli"),
    ("arborio", "RiceArborio"),
    ("baldo", "RiceBaldo"),
    ("balilla", "RiceBalilla"),
    ("basmati", "RiceBasmati"),
    ("venere", "RiceBlackVenere"),
    ("bomba", "RiceBomba"),
    ("castelmochi", "RiceCastelmochi"),
    ("gladio", "RiceGladio"),
    ("jasmine", "RiceJasmine"),
    ("loto", "RiceLoto"),
    ("nishiki", "RiceNishiki"),
    ("ribe", "RiceRibe"),
    ("ris rus", "RiceRisRus"),
    ("roma", "RiceRoma"),
    ("samba", "RiceSamba"),
    ("selenio", "RiceSelenio"),
    ("thaibonnet", "RiceThaibonnet"),
    ("ulisse", "RiceUlisse"),
    ("volano", "RiceVolano"),
    ("augusto", "RiceAugusto"),
    ("argo", "RiceArgo"),
    ("yume", "RiceYume"),
    ("crlb1", "RiceCRLB1"),
    ("crw3", "RiceCRW3"),
]

UNICODE_FRACTIONS = {
    "½": "1/2",
    "⅓": "1/3",
    "⅔": "2/3",
    "¼": "1/4",
    "¾": "3/4",
    "⅕": "1/5",
    "⅛": "1/8",
}


def slugify(text: str, max_len: int = 60) -> str:
    """Create a deterministic ASCII identifier slug."""
    norm = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", norm).strip("_").lower()
    if not slug:
        slug = hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]
    if len(slug) > max_len:
        digest = hashlib.sha1(text.encode("utf-8")).hexdigest()[:6]
        slug = f"{slug[: max_len - 7]}_{digest}"
    return slug


def make_uri(prefix: str, key: str) -> URIRef:
    """Build a deterministic data IRI with a short collision-resistant suffix if needed."""
    return DATA[f"{prefix}_{slugify(key)}"]


def parse_decimal(raw: Optional[str]) -> Optional[Decimal]:
    """Parse plain decimals, comma decimals, and simple/mixed fractions (e.g. '1/2', '1 1/2')."""
    if not raw:
        return None
    s = raw.strip()
    for uf, ascii_f in UNICODE_FRACTIONS.items():
        s = s.replace(uf, f" {ascii_f} ")
    s = s.strip().replace(",", ".")
    # Mixed fraction: e.g. '1 1/2'
    m = re.fullmatch(r"(\d+)\s+(\d+)\s*/\s*(\d+)", s)
    if m:
        whole, num, den = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if den != 0:
            return Decimal(whole) + (Decimal(num) / Decimal(den))
    # Simple fraction: e.g. '1/2'
    m = re.fullmatch(r"(\d+)\s*/\s*(\d+)", s)
    if m:
        num, den = int(m.group(1)), int(m.group(2))
        if den != 0:
            return Decimal(num) / Decimal(den)
    try:
        val = Decimal(s)
        if val.is_finite():
            return val
    except InvalidOperation:
        return None
    return None


def parse_iso_duration_minutes(dur: Optional[str]) -> Optional[int]:
    """Parse ISO-8601 duration like 'PT20M' or 'PT1H30M' into integer minutes."""
    if not dur:
        return None
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", dur.strip())
    if not m:
        return None
    days = int(m.group(1) or 0)
    hours = int(m.group(2) or 0)
    mins = int(m.group(3) or 0)
    secs = int(m.group(4) or 0)
    total = days * 1440 + hours * 60 + mins + (1 if secs >= 30 else 0)
    return total


def parse_servings(raw: Optional[str]) -> Tuple[Optional[int], Optional[str]]:
    """Extract positive integer servings and keep original text when non-numeric."""
    if raw is None:
        return None, None
    s = str(raw).strip()
    if not s:
        return None, None
    m = re.search(r"\b(\d+)\b", s)
    num = int(m.group(1)) if m else None
    if num is not None and num <= 0:
        num = None
    return num, s


def ensure_unit(g: Graph, unit_cache: Dict[str, URIRef], raw_unit: Optional[str]) -> Optional[URIRef]:
    """Return a canonical :Unit individual IRI for a unit string, adding it to the graph once."""
    if not raw_unit:
        return None
    key = raw_unit.strip().rstrip(".,*").lower()
    if not key:
        return None
    canon = UNIT_ALIASES.get(key)
    if canon and canon in UNIT_DEFS:
        slug, en_lbl, it_lbl = UNIT_DEFS[canon]
        uri = DATA[slug]
        if uri not in unit_cache:
            g.add((uri, RDF.type, OWL.NamedIndividual))
            g.add((uri, RDF.type, RICE.Unit))
            g.add((uri, RDFS.label, Literal(en_lbl, lang="en")))
            g.add((uri, RDFS.label, Literal(it_lbl, lang="it")))
            unit_cache[canon] = uri
        return unit_cache[canon]
    if key not in unit_cache:
        uri = make_uri("unit", key)
        g.add((uri, RDF.type, OWL.NamedIndividual))
        g.add((uri, RDF.type, RICE.Unit))
        g.add((uri, RDFS.label, Literal(raw_unit.strip())))
        unit_cache[key] = uri
    return unit_cache[key]


def ensure_study(
    g: Graph,
    study_cache: Dict[str, URIRef],
    study_key: str,
    label: str,
    uri_str: Optional[str] = None,
) -> URIRef:
    """Return a canonical :Study individual IRI."""
    if study_key not in study_cache:
        s_uri = DATA[f"study_{slugify(study_key)}"]
        g.add((s_uri, RDF.type, OWL.NamedIndividual))
        g.add((s_uri, RDF.type, RICE.Study))
        g.add((s_uri, RICE.studyLabel, Literal(label, datatype=XSD.string)))
        g.add((s_uri, RDFS.label, Literal(study_key)))
        if uri_str and uri_str.startswith("http"):
            g.add((s_uri, RICE.studyURI, Literal(uri_str, datatype=XSD.anyURI)))
        study_cache[study_key] = s_uri
    return study_cache[study_key]


def ensure_named_entity(
    g: Graph,
    cache: Dict[str, URIRef],
    cls: URIRef,
    prefix: str,
    label: str,
    lang: Optional[str] = None,
) -> URIRef:
    """Create or reuse a simple named entity (:Cuisine, :Region, :RecipeCategory)."""
    norm = label.strip().lower()
    if norm not in cache:
        uri = make_uri(prefix, norm)
        g.add((uri, RDF.type, OWL.NamedIndividual))
        g.add((uri, RDF.type, cls))
        g.add((uri, RDFS.label, Literal(label.strip(), lang=lang) if lang else Literal(label.strip())))
        cache[norm] = uri
    return cache[norm]


def classify_rice_ingredient(text: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """
    Classify an ingredient phrase.
    Returns (kind, cultivar_id, rice_type_id) where kind is
      "grain"   -> :Rice (plain grain, optionally with cultivar / rice type),
      "product" -> :RiceProduct (rice flour, starch, prepared risotto, ...),
      None      -> plain :Ingredient.
    """
    low = text.lower()
    if any(pat in low for pat in NON_RICE_DERIVATIVE_PATTERNS):
        return None, None, None
    if any(pat in low for pat in RICE_PRODUCT_PATTERNS):
        return "product", None, None
    # Match word 'riso' or 'rice' (avoid matching e.g. 'risotto' as grain)
    is_rice = bool(re.search(r"\b(riso|rice)\b", low))
    cultivar_id = None
    for kw, cid in CULTIVAR_KEYWORDS:
        if re.search(rf"\b{re.escape(kw)}\b", low):
            cultivar_id = cid
            is_rice = True
            break
    rice_type_id = None
    if is_rice and not cultivar_id:
        if any(k in low for k in ["glutinous", "sweet rice", "sticky rice", "waxy"]):
            rice_type_id = "RiceGlutinous"
        elif any(k in low for k in ["short-grain", "short grain", "sushi rice"]):
            rice_type_id = "RiceShortGrain"
    if is_rice:
        return "grain", cultivar_id, rice_type_id
    if PREPARED_RICE_DISH_RE.search(low):
        return "product", None, None
    return None, None, None


def build_genopheno_abox(
    g: Graph,
    unit_cache: Dict[str, URIRef],
    study_cache: Dict[str, URIRef],
) -> Dict[str, URIRef]:
    """Populate Varieties, RiceTypes, Genotypes, Phenotypes, TraitObservations, and Rice ingredients."""
    gp_dir = os.path.join(HERE, "genopheno")
    ds_uri = DATA["dataset_genopheno"]
    g.add((ds_uri, RDF.type, OWL.NamedIndividual))
    g.add((ds_uri, RDF.type, RICE.Dataset))
    g.add((ds_uri, RDFS.label, Literal("Rice Cultivar Genotype & Phenotype Dataset", lang="en")))

    # Load NCBI SRA metadata keyed by variety name where used_in_ontology == yes
    ncbi_by_variety: Dict[str, List[dict]] = {}
    ncbi_path = os.path.join(gp_dir, "ncbi_carnaroli_vialone_nano.csv")
    if os.path.exists(ncbi_path):
        with open(ncbi_path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row.get("used_in_ontology", "").strip().lower() == "yes":
                    ncbi_by_variety.setdefault(row["variety"].strip().lower(), []).append(row)

    cultivar_phenotypes: Dict[str, URIRef] = {}
    cultivar_rice_ingredients: Dict[str, URIRef] = {}

    # 1. cultivar_genotype_phenotype.csv
    cgp_path = os.path.join(gp_dir, "cultivar_genotype_phenotype.csv")
    with open(cgp_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cid = row["cultivar_id"].strip()
            var_uri = DATA[cid]
            g.add((var_uri, RDF.type, OWL.NamedIndividual))
            g.add((var_uri, RDF.type, RICE.Variety))
            g.add((var_uri, RICE.varietyIsInDataset, ds_uri))
            if row.get("label_it"):
                g.add((var_uri, RDFS.label, Literal(row["label_it"].strip(), lang="it")))
            short_name = cid[4:] if cid.startswith("Rice") else cid
            g.add((var_uri, RDFS.label, Literal(short_name, lang="en")))

            # Corresponding :Rice ingredient individual for linking recipes to this cultivar
            rice_uri = DATA[f"ing_rice_{slugify(short_name)}"]
            g.add((rice_uri, RDF.type, OWL.NamedIndividual))
            g.add((rice_uri, RDF.type, RICE.Rice))
            g.add((rice_uri, RICE.isDerivedFromVariety, var_uri))
            if row.get("label_it"):
                g.add((rice_uri, RDFS.label, Literal(row["label_it"].strip(), lang="it")))
            cultivar_rice_ingredients[cid] = rice_uri

            # Genotype (from RiceVarMap / Zhao / NCBI)
            has_geno = any(
                row.get(k, "").strip()
                for k in ["genotype_uri", "genotype_accession", "genotype_source", "genotype_subpopulation"]
            )
            if has_geno:
                geno_uri = DATA[f"genotype_{slugify(cid)}"]
                g.add((geno_uri, RDF.type, OWL.NamedIndividual))
                g.add((geno_uri, RDF.type, RICE.Genotype))
                g.add((var_uri, RICE.hasGenotype, geno_uri))
                if row.get("genotype_accession", "").strip():
                    g.add((geno_uri, RICE.accessionId, Literal(row["genotype_accession"].strip(), datatype=XSD.string)))
                if row.get("genotype_subpopulation", "").strip():
                    g.add((geno_uri, RICE.subpopulation, Literal(row["genotype_subpopulation"].strip(), datatype=XSD.string)))
                if row.get("genotype_country", "").strip():
                    g.add((geno_uri, RICE.originCountry, Literal(row["genotype_country"].strip(), datatype=XSD.string)))
                if row.get("genotype_uri", "").strip():
                    g.add((geno_uri, RICE.genotypeRecordURI, Literal(row["genotype_uri"].strip(), datatype=XSD.anyURI)))
                if row.get("genotype_notes", "").strip():
                    g.add((geno_uri, RICE.genotypeNotes, Literal(row["genotype_notes"].strip(), datatype=XSD.string)))
                if row.get("genotype_source", "").strip():
                    st = ensure_study(g, study_cache, f"geno_{cid}", row["genotype_source"].strip())
                    g.add((geno_uri, RICE.fromStudy, st))

                # Attach NCBI SRA details if present
                for n_idx, nrow in enumerate(ncbi_by_variety.get(short_name.lower(), []), start=1):
                    target_geno = geno_uri if n_idx == 1 else DATA[f"genotype_{slugify(cid)}_ncbi_{n_idx}"]
                    if n_idx > 1:
                        g.add((target_geno, RDF.type, OWL.NamedIndividual))
                        g.add((target_geno, RDF.type, RICE.Genotype))
                        g.add((var_uri, RICE.hasGenotype, target_geno))
                    if nrow.get("biosample"):
                        g.add((target_geno, RICE.biosampleId, Literal(nrow["biosample"].strip(), datatype=XSD.string)))
                    if nrow.get("sra_experiment"):
                        g.add((target_geno, RICE.sraExperimentId, Literal(nrow["sra_experiment"].strip(), datatype=XSD.string)))
                    if nrow.get("sra_run"):
                        g.add((target_geno, RICE.sraRunId, Literal(nrow["sra_run"].strip(), datatype=XSD.string)))
                    if nrow.get("bioproject"):
                        g.add((target_geno, RICE.bioprojectId, Literal(nrow["bioproject"].strip(), datatype=XSD.string)))
                    if nrow.get("data_type"):
                        g.add((target_geno, RICE.sequencingDataType, Literal(nrow["data_type"].strip(), datatype=XSD.string)))
                    gb = parse_decimal(nrow.get("gigabases"))
                    if gb is not None:
                        g.add((target_geno, RICE.gigabases, Literal(gb, datatype=XSD.decimal)))

            # Phenotype profile (Ente Nazionale Risi)
            pheno_uri = DATA[f"phenotype_{slugify(cid)}"]
            cultivar_phenotypes[cid] = pheno_uri
            has_ente_pheno = any(row.get(col, "").strip() for col, _, _ in ENTE_RISI_TRAITS) or bool(
                row.get("recommended_use", "").strip()
            )
            if has_ente_pheno:
                g.add((pheno_uri, RDF.type, OWL.NamedIndividual))
                g.add((pheno_uri, RDF.type, RICE.Phenotype))
                g.add((var_uri, RICE.hasPhenotype, pheno_uri))
                if row.get("recommended_use", "").strip():
                    g.add((pheno_uri, RICE.recommendedUse, Literal(row["recommended_use"].strip(), datatype=XSD.string)))
                if row.get("phenotype_uri", "").strip():
                    g.add((pheno_uri, RICE.phenotypeRecordURI, Literal(row["phenotype_uri"].strip(), datatype=XSD.anyURI)))
                if row.get("phenotype_notes", "").strip():
                    g.add((pheno_uri, RICE.phenotypeNotes, Literal(row["phenotype_notes"].strip(), datatype=XSD.string)))
                ente_study = ensure_study(
                    g,
                    study_cache,
                    "ente_nazionale_risi",
                    "Ente Nazionale Risi, Dati_riso_rev.01 (riso lavorato)",
                    "https://www.enterisi.it/",
                )
                g.add((pheno_uri, RICE.fromStudy, ente_study))

                for col, trait_id, unit_str in ENTE_RISI_TRAITS:
                    val = parse_decimal(row.get(col))
                    if val is None:
                        continue
                    obs_uri = DATA[f"obs_{slugify(cid)}_ente_{slugify(trait_id)}"]
                    g.add((obs_uri, RDF.type, OWL.NamedIndividual))
                    g.add((obs_uri, RDF.type, RICE.TraitObservation))
                    g.add((obs_uri, RICE.isObservationOfPhenotype, pheno_uri))
                    g.add((obs_uri, RICE.observesTrait, RICE[trait_id]))
                    g.add((obs_uri, RICE.fromStudy, ente_study))
                    g.add((obs_uri, RICE.numericValue, Literal(val, datatype=XSD.decimal)))
                    unit_uri = ensure_unit(g, unit_cache, unit_str)
                    if unit_uri:
                        g.add((obs_uri, RICE.hasObservationUnit, unit_uri))

    # 2. cultivar_phenotypes_ricevarmap.csv
    cpr_path = os.path.join(gp_dir, "cultivar_phenotypes_ricevarmap.csv")
    with open(cpr_path, encoding="utf-8") as f:
        for idx, row in enumerate(csv.DictReader(f), start=1):
            cid = row["cultivar_id"].strip()
            var_uri = DATA[cid]
            pheno_uri = cultivar_phenotypes.setdefault(cid, DATA[f"phenotype_{slugify(cid)}"])
            if (pheno_uri, RDF.type, RICE.Phenotype) not in g:
                g.add((pheno_uri, RDF.type, OWL.NamedIndividual))
                g.add((pheno_uri, RDF.type, RICE.Phenotype))
                g.add((var_uri, RICE.hasPhenotype, pheno_uri))

            st_uri = ensure_study(
                g,
                study_cache,
                row["study"].strip(),
                row["study_label"].strip(),
                row.get("study_uri", "").strip(),
            )
            trait_id = row["trait_id"].strip()
            obs_uri = DATA[f"obs_{slugify(cid)}_{slugify(row['study'])}_{slugify(trait_id)}_{idx}"]
            g.add((obs_uri, RDF.type, OWL.NamedIndividual))
            g.add((obs_uri, RDF.type, RICE.TraitObservation))
            g.add((obs_uri, RICE.isObservationOfPhenotype, pheno_uri))
            g.add((obs_uri, RICE.observesTrait, RICE[trait_id]))
            g.add((obs_uri, RICE.fromStudy, st_uri))

            num_val = parse_decimal(row.get("value"))
            if num_val is not None:
                g.add((obs_uri, RICE.numericValue, Literal(num_val, datatype=XSD.decimal)))
            elif row.get("value", "").strip():
                g.add((obs_uri, RICE.qualitativeValue, Literal(row["value"].strip(), datatype=XSD.string)))

            unit_uri = ensure_unit(g, unit_cache, row.get("unit"))
            if unit_uri:
                g.add((obs_uri, RICE.hasObservationUnit, unit_uri))

            if row.get("accession_id", "").strip():
                g.add((obs_uri, RICE.matchedAccessionId, Literal(row["accession_id"].strip(), datatype=XSD.string)))
            if row.get("accession_name", "").strip():
                g.add((obs_uri, RICE.matchedAccessionName, Literal(row["accession_name"].strip(), datatype=XSD.string)))
            if row.get("match", "").strip():
                g.add((obs_uri, RICE.matchQuality, Literal(row["match"].strip(), datatype=XSD.string)))
            if row.get("match_notes", "").strip():
                g.add((obs_uri, RICE.matchNotes, Literal(row["match_notes"].strip(), datatype=XSD.string)))

    # 3. rice_type_phenotypes_korea.csv
    rtk_path = os.path.join(gp_dir, "rice_type_phenotypes_korea.csv")
    with open(rtk_path, encoding="utf-8") as f:
        for idx, row in enumerate(csv.DictReader(f), start=1):
            tid = row["type_id"].strip()
            type_uri = DATA[tid]
            if (type_uri, RDF.type, RICE.RiceType) not in g:
                g.add((type_uri, RDF.type, OWL.NamedIndividual))
                g.add((type_uri, RDF.type, RICE.RiceType))
                g.add((type_uri, RICE.riceTypeIsInDataset, ds_uri))
                lbl = "short-grain rice" if tid == "RiceShortGrain" else "glutinous rice"
                g.add((type_uri, RDFS.label, Literal(lbl, lang="en")))

                # Corresponding :Rice ingredient linked to this :RiceType
                rice_type_ing = DATA[f"ing_rice_type_{slugify(tid)}"]
                g.add((rice_type_ing, RDF.type, OWL.NamedIndividual))
                g.add((rice_type_ing, RDF.type, RICE.Rice))
                g.add((rice_type_ing, RICE.hasRiceType, type_uri))
                g.add((rice_type_ing, RDFS.label, Literal(lbl, lang="en")))

            pheno_uri = DATA[f"phenotype_{slugify(tid)}"]
            if (pheno_uri, RDF.type, RICE.Phenotype) not in g:
                g.add((pheno_uri, RDF.type, OWL.NamedIndividual))
                g.add((pheno_uri, RDF.type, RICE.Phenotype))
                g.add((type_uri, RICE.hasPhenotype, pheno_uri))

            st_uri = ensure_study(
                g,
                study_cache,
                row["study"].strip(),
                row["study_label"].strip(),
                row.get("study_uri", "").strip(),
            )
            trait_id = row["trait_id"].strip()
            obs_uri = DATA[f"obs_{slugify(tid)}_{slugify(trait_id)}_{idx}"]
            g.add((obs_uri, RDF.type, OWL.NamedIndividual))
            g.add((obs_uri, RDF.type, RICE.TraitObservation))
            g.add((obs_uri, RICE.isObservationOfPhenotype, pheno_uri))
            g.add((obs_uri, RICE.observesTrait, RICE[trait_id]))
            g.add((obs_uri, RICE.fromStudy, st_uri))

            if row.get("n", "").strip().isdigit():
                g.add((obs_uri, RICE.sampleSize, Literal(int(row["n"]), datatype=XSD.positiveInteger)))
            for col, prop in [("median", RICE.medianValue), ("min", RICE.minValue), ("max", RICE.maxValue)]:
                val = parse_decimal(row.get(col))
                if val is not None:
                    g.add((obs_uri, prop, Literal(val, datatype=XSD.decimal)))
            unit_uri = ensure_unit(g, unit_cache, row.get("unit"))
            if unit_uri:
                g.add((obs_uri, RICE.hasObservationUnit, unit_uri))
            if row.get("population", "").strip():
                g.add((obs_uri, RICE.populationDescription, Literal(row["population"].strip(), datatype=XSD.string)))
            if row.get("accessions", "").strip():
                g.add((obs_uri, RICE.sampledAccessions, Literal(row["accessions"].strip(), datatype=XSD.string)))

    return cultivar_rice_ingredients


def parse_gz_quantity(qty_str: str) -> Tuple[Optional[Decimal], Optional[str], Optional[str], Optional[str]]:
    """
    Heuristic parser for GialloZafferano quantity strings like '320 g', '(per risotti) 320 g', 'q.b.', '1 bustina'.
    Returns (numeric_qty, unit_str, note_str, raw_qty_text).
    """
    raw = qty_str.strip()
    if not raw:
        return None, None, None, None
    notes: List[str] = []
    cleaned = raw
    for paren in re.findall(r"\([^)]*\)", raw):
        notes.append(paren.strip("() "))
        cleaned = cleaned.replace(paren, " ")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    m = re.search(r"(\d+(?:[.,]\d+)?(?:\s*/\s*\d+)?)\s*([a-zA-Z]+)?\s*$", cleaned)
    if m:
        num = parse_decimal(m.group(1))
        unit = m.group(2)
        prefix_note = cleaned[: m.start()].strip(" ,;:-")
        if prefix_note:
            notes.insert(0, prefix_note)
        note_str = "; ".join(n for n in notes if n) or None
        if num is not None:
            return num, unit, note_str, None if unit else raw
    note_str = "; ".join(n for n in notes if n) or None
    return None, None, note_str, raw


def parse_plain_ingredient_line(line: str) -> Tuple[Optional[Decimal], Optional[str], str, Optional[str]]:
    """
    Parse free-text ingredient lines such as '750 g di riso Arborio' or '2 bowls Cooked rice'.
    Returns (quantity, unit, ingredient_name, raw_qty_text).
    """
    s = line.strip()
    # Pattern: "<num> <unit> (di|d'|of)? <name>"
    m = re.match(
        r"^(\d+(?:[.,]\d+)?(?:\s+\d+/\d+|\s*/\s*\d+)?)\s+"
        r"(g|gr|grammi|kg|mg|ml|l|lt|litro|litri|dl|cl|tbsp|tsp|cups?|bowls?|oz|lbs?|pounds?|"
        r"cucchiai[o]?|cucchiain[oi]|tazz[ae]|pizzic[oi]|spicchi[o]?|fett[ae]|fogli[ae]|bustin[ae]|"
        r"mazz[oi]|mazzetto|pieces?|cloves?)\b\s*(?:di\s+|d['’]\s*|of\s+)?(.+)$",
        s,
        flags=re.IGNORECASE,
    )
    if m:
        qty = parse_decimal(m.group(1))
        unit = m.group(2)
        name = m.group(3).strip()
        return qty, unit, name, None

    # Pattern: "<num> <name>" (unitless count, e.g. '4 uova')
    m2 = re.match(r"^(\d+(?:[.,]\d+)?(?:\s*/\s*\d+)?)\s+(.+)$", s)
    if m2:
        qty = parse_decimal(m2.group(1))
        name = m2.group(2).strip()
        return qty, None, name, None

    return None, None, s, None


def get_ingredient_uri(
    g: Graph,
    ing_cache: Dict[str, URIRef],
    cultivar_rice: Dict[str, URIRef],
    name: str,
    context_text: str,
    lang: str,
) -> URIRef:
    """Resolve an ingredient name + context to a :Rice (cultivar/type/generic), :RiceProduct or :Ingredient URI."""
    combined = f"{name} {context_text}".strip()
    kind, cultivar_id, rice_type_id = classify_rice_ingredient(combined)
    if kind == "grain":
        if cultivar_id and cultivar_id in cultivar_rice:
            return cultivar_rice[cultivar_id]
        if rice_type_id:
            return DATA[f"ing_rice_type_{slugify(rice_type_id)}"]
        uri = DATA["ing_rice_generic"]
        if uri not in ing_cache.values():
            g.add((uri, RDF.type, OWL.NamedIndividual))
            g.add((uri, RDF.type, RICE.Rice))
            g.add((uri, RDFS.label, Literal("rice", lang="en")))
            g.add((uri, RDFS.label, Literal("riso", lang="it")))
            ing_cache["__generic_rice__"] = uri
        return uri

    clean_name = re.sub(r"\s+", " ", name.strip(" ,.;:"))
    key = clean_name.lower()
    if key not in ing_cache:
        uri = make_uri("ing", key)
        g.add((uri, RDF.type, OWL.NamedIndividual))
        g.add((uri, RDF.type, RICE.RiceProduct if kind == "product" else RICE.Ingredient))
        g.add((uri, RDFS.label, Literal(clean_name, lang=lang)))
        ing_cache[key] = uri
    return ing_cache[key]


def add_usage(
    g: Graph,
    rec_uri: URIRef,
    rec_slug: str,
    idx: int,
    ing_uri: URIRef,
    unit_cache: Dict[str, URIRef],
    qty: Optional[Decimal] = None,
    unit_str: Optional[str] = None,
    raw_qty: Optional[str] = None,
    note: Optional[str] = None,
    group: Optional[str] = None,
) -> None:
    """Add an :IngredientUsage individual linked to recipe and ingredient."""
    u_uri = DATA[f"usage_{rec_slug}_{idx}"]
    g.add((u_uri, RDF.type, OWL.NamedIndividual))
    g.add((u_uri, RDF.type, RICE.IngredientUsage))
    g.add((u_uri, RICE.isIngredientUsageOf, rec_uri))
    g.add((u_uri, RICE.usesIngredient, ing_uri))
    if qty is not None:
        g.add((u_uri, RICE.hasQuantity, Literal(qty, datatype=XSD.decimal)))
    if raw_qty:
        g.add((u_uri, RICE.rawQuantityText, Literal(raw_qty, datatype=XSD.string)))
    unit_uri = ensure_unit(g, unit_cache, unit_str)
    if unit_uri:
        g.add((u_uri, RICE.hasUnit, unit_uri))
    if note:
        g.add((u_uri, RICE.preparationNote, Literal(note, datatype=XSD.string)))
    if group:
        g.add((u_uri, RICE.ingredientGroup, Literal(group, datatype=XSD.string)))


def add_step(
    g: Graph,
    rec_uri: URIRef,
    rec_slug: str,
    step_num: int,
    text: str,
    lang: str,
    group: Optional[str] = None,
    image: Optional[str] = None,
) -> None:
    """Add an ordered :PreparationStep individual."""
    s_uri = DATA[f"step_{rec_slug}_{step_num}"]
    g.add((s_uri, RDF.type, OWL.NamedIndividual))
    g.add((s_uri, RDF.type, RICE.PreparationStep))
    g.add((s_uri, RICE.isPreparationStepOf, rec_uri))
    g.add((s_uri, RICE.stepNumber, Literal(step_num, datatype=XSD.positiveInteger)))
    g.add((s_uri, RICE.instructionText, Literal(text.strip(), lang=lang)))
    if group:
        g.add((s_uri, RICE.stepGroup, Literal(group.strip(), datatype=XSD.string)))
    if image:
        g.add((s_uri, RICE.stepImage, Literal(image.strip(), datatype=XSD.anyURI)))


def build_recipes_abox(
    g: Graph,
    unit_cache: Dict[str, URIRef],
    cultivar_rice: Dict[str, URIRef],
    include_non_italian: bool = False,
) -> Dict[str, int]:
    """Populate Recipes, IngredientUsages, Ingredients, PreparationSteps, and metadata from recipes/."""
    ing_cache: Dict[str, URIRef] = {}
    cuisine_cache: Dict[str, URIRef] = {}
    region_cache: Dict[str, URIRef] = {}
    category_cache: Dict[str, URIRef] = {}
    counts: Dict[str, int] = {}

    italian_cuisine = ensure_named_entity(g, cuisine_cache, RICE.Cuisine, "cuisine", "Italian", "en")

    # 1. GialloZafferano
    gz_files = [("giallozafferano_it", "GialloZafferano Italian Rice Recipes", "recipes/giallozafferano/ricette_riso.json")]
    if include_non_italian:
        gz_files.append(
            ("giallozafferano_non_it", "GialloZafferano Non-Italian Rice Recipes", "recipes/giallozafferano/ricette_riso_non_italiane.json")
        )
    for ds_key, ds_lbl, rel_path in gz_files:
        ds_uri = DATA[f"dataset_{ds_key}"]
        g.add((ds_uri, RDF.type, OWL.NamedIndividual))
        g.add((ds_uri, RDF.type, RICE.Dataset))
        g.add((ds_uri, RDFS.label, Literal(ds_lbl, lang="en")))
        with open(os.path.join(HERE, rel_path), encoding="utf-8") as f:
            data = json.load(f)
        counts[ds_key] = len(data)
        for idx, rec in enumerate(data, start=1):
            sid = str(rec.get("source_id", idx))
            rec_slug = f"{ds_key}_{sid}_{slugify(rec['title'], 30)}"
            rec_uri = DATA[f"recipe_{rec_slug}"]
            g.add((rec_uri, RDF.type, OWL.NamedIndividual))
            g.add((rec_uri, RDF.type, RICE.Recipe))
            g.add((rec_uri, RICE.isInDataset, ds_uri))
            g.add((rec_uri, RDFS.label, Literal(rec["title"].strip(), lang="it")))
            g.add((rec_uri, RICE.sourceId, Literal(sid, datatype=XSD.string)))
            if rec.get("url"):  # present in files downloaded with giallozafferano_scraper.py
                g.add((rec_uri, RICE.sourceURL, Literal(rec["url"].strip(), datatype=XSD.anyURI)))
            if ds_key == "giallozafferano_it":
                g.add((rec_uri, RICE.hasCuisine, italian_cuisine))

            for i_idx, item in enumerate(rec.get("ingredients", []), start=1):
                ing_name = (item.get("ingredient") or "").strip()
                qty_raw = (item.get("quantity") or "").strip()
                num, unit_str, note, unparsed = parse_gz_quantity(qty_raw)
                ing_uri = get_ingredient_uri(g, ing_cache, cultivar_rice, ing_name, qty_raw, "it")
                add_usage(g, rec_uri, rec_slug, i_idx, ing_uri, unit_cache, num, unit_str, unparsed, note)

            prep_text = (rec.get("preparation") or "").strip()
            if prep_text:
                add_step(g, rec_uri, rec_slug, 1, prep_text, "it")

    # 2. Accademia Italiana della Cucina
    acc_ds = DATA["dataset_accademia"]
    g.add((acc_ds, RDF.type, OWL.NamedIndividual))
    g.add((acc_ds, RDF.type, RICE.Dataset))
    g.add((acc_ds, RDFS.label, Literal("Accademia Italiana della Cucina Rice Recipes", lang="en")))
    with open(os.path.join(HERE, "recipes/AccademiaItalianaDellaCucina/ricette_riso.json"), encoding="utf-8") as f:
        acc_data = json.load(f)
    counts["accademia"] = len(acc_data)
    for idx, rec in enumerate(acc_data, start=1):
        rec_slug = f"acc_{idx}_{slugify(rec['name'], 30)}"
        rec_uri = DATA[f"recipe_{rec_slug}"]
        g.add((rec_uri, RDF.type, OWL.NamedIndividual))
        g.add((rec_uri, RDF.type, RICE.Recipe))
        g.add((rec_uri, RICE.isInDataset, acc_ds))
        g.add((rec_uri, RICE.hasCuisine, italian_cuisine))
        g.add((rec_uri, RDFS.label, Literal(rec["name"].strip(), lang="it")))
        if rec.get("url"):
            g.add((rec_uri, RICE.sourceURL, Literal(rec["url"].strip(), datatype=XSD.anyURI)))
        if rec.get("region"):
            reg_uri = ensure_named_entity(g, region_cache, RICE.Region, "region", rec["region"], "it")
            g.add((rec_uri, RICE.hasRegion, reg_uri))
        if rec.get("category"):
            cat_uri = ensure_named_entity(g, category_cache, RICE.RecipeCategory, "cat", rec["category"], "it")
            g.add((rec_uri, RICE.hasCategory, cat_uri))

        current_group: Optional[str] = None
        usage_idx = 0
        ing_lines = list(rec.get("ingredients", [])) + ACCADEMIA_INGREDIENT_FIXES.get((rec.get("url") or "").strip(), [])
        for line in ing_lines:
            s = line.strip()
            if not s:
                continue
            if re.match(r"^ingredienti\s+per\b", s, flags=re.IGNORECASE):
                srv_num, srv_txt = parse_servings(s)
                if srv_num:
                    g.add((rec_uri, RICE.servings, Literal(srv_num, datatype=XSD.positiveInteger)))
                if srv_txt:
                    g.add((rec_uri, RICE.servingsText, Literal(srv_txt, datatype=XSD.string)))
                continue
            if s.endswith(":"):
                current_group = s.rstrip(":").strip()
                continue
            usage_idx += 1
            qty, unit_str, name, raw_q = parse_plain_ingredient_line(s)
            ing_uri = get_ingredient_uri(g, ing_cache, cultivar_rice, name, s, "it")
            add_usage(g, rec_uri, rec_slug, usage_idx, ing_uri, unit_cache, qty, unit_str, raw_q, group=current_group)

        proc = (rec.get("process") or "").strip()
        if proc:
            add_step(g, rec_uri, rec_slug, 1, proc, "it")

    # 3. K-Food Archive
    kfa_ds = DATA["dataset_kfoodarchive"]
    g.add((kfa_ds, RDF.type, OWL.NamedIndividual))
    g.add((kfa_ds, RDF.type, RICE.Dataset))
    g.add((kfa_ds, RDFS.label, Literal("K-Food Archive Rice Recipes", lang="en")))
    with open(os.path.join(HERE, "recipes/kfoodarchive/rice_recipes_kfoodarchive.json"), encoding="utf-8") as f:
        kfa_data = json.load(f)
    counts["kfoodarchive"] = len(kfa_data)
    for idx, rec in enumerate(kfa_data, start=1):
        rec_slug = f"kfa_{idx}_{slugify(rec['title'], 30)}"
        rec_uri = DATA[f"recipe_{rec_slug}"]
        g.add((rec_uri, RDF.type, OWL.NamedIndividual))
        g.add((rec_uri, RDF.type, RICE.Recipe))
        g.add((rec_uri, RICE.isInDataset, kfa_ds))
        g.add((rec_uri, RDFS.label, Literal(rec["title"].strip(), lang="en")))
        if rec.get("korean_name"):
            g.add((rec_uri, RDFS.label, Literal(rec["korean_name"].strip(), lang="ko")))
        if rec.get("source_url"):
            g.add((rec_uri, RICE.sourceURL, Literal(rec["source_url"].strip(), datatype=XSD.anyURI)))
        if rec.get("description"):
            g.add((rec_uri, RICE.recipeDescription, Literal(rec["description"].strip(), lang="en")))
        if rec.get("difficulty"):
            g.add((rec_uri, RICE.difficulty, Literal(rec["difficulty"].strip(), datatype=XSD.string)))
        if rec.get("image"):
            g.add((rec_uri, RICE.recipeImage, Literal(rec["image"].strip(), datatype=XSD.anyURI)))
        if rec.get("cuisine"):
            cui_uri = ensure_named_entity(g, cuisine_cache, RICE.Cuisine, "cuisine", rec["cuisine"], "en")
            g.add((rec_uri, RICE.hasCuisine, cui_uri))
        if rec.get("category"):
            cat_uri = ensure_named_entity(g, category_cache, RICE.RecipeCategory, "cat", rec["category"], "en")
            g.add((rec_uri, RICE.hasCategory, cat_uri))
        for field, prop in [
            ("prep_time", RICE.prepTimeMinutes),
            ("cook_time", RICE.cookTimeMinutes),
            ("total_time", RICE.totalTimeMinutes),
        ]:
            mins = parse_iso_duration_minutes(rec.get(field))
            if mins is not None:
                g.add((rec_uri, prop, Literal(mins, datatype=XSD.nonNegativeInteger)))
        srv_num, srv_txt = parse_servings(rec.get("servings"))
        if srv_num:
            g.add((rec_uri, RICE.servings, Literal(srv_num, datatype=XSD.positiveInteger)))
        if srv_txt:
            g.add((rec_uri, RICE.servingsText, Literal(srv_txt, datatype=XSD.string)))

        for i_idx, line in enumerate(rec.get("ingredients", []), start=1):
            qty, unit_str, name, raw_q = parse_plain_ingredient_line(line)
            ing_uri = get_ingredient_uri(g, ing_cache, cultivar_rice, name, line, "en")
            add_usage(g, rec_uri, rec_slug, i_idx, ing_uri, unit_cache, qty, unit_str, raw_q)

        for s_idx, st in enumerate(rec.get("instructions", []), start=1):
            step_num = int(st.get("step") or s_idx)
            add_step(g, rec_uri, rec_slug, step_num, st.get("text", ""), "en", image=st.get("image"))

    # 4. My Korean Kitchen
    mkk_ds = DATA["dataset_mykoreankitchen"]
    g.add((mkk_ds, RDF.type, OWL.NamedIndividual))
    g.add((mkk_ds, RDF.type, RICE.Dataset))
    g.add((mkk_ds, RDFS.label, Literal("My Korean Kitchen Rice Recipes", lang="en")))
    with open(os.path.join(HERE, "recipes/mykoreankitchen/rice_recipes_mykoreankitchen.json"), encoding="utf-8") as f:
        mkk_data = json.load(f)
    counts["mykoreankitchen"] = len(mkk_data)
    for idx, rec in enumerate(mkk_data, start=1):
        rec_slug = f"mkk_{idx}_{slugify(rec['title'], 30)}"
        rec_uri = DATA[f"recipe_{rec_slug}"]
        g.add((rec_uri, RDF.type, OWL.NamedIndividual))
        g.add((rec_uri, RDF.type, RICE.Recipe))
        g.add((rec_uri, RICE.isInDataset, mkk_ds))
        g.add((rec_uri, RDFS.label, Literal(rec["title"].strip(), lang="en")))
        if rec.get("source_url"):
            g.add((rec_uri, RICE.sourceURL, Literal(rec["source_url"].strip(), datatype=XSD.anyURI)))
        if rec.get("author"):
            g.add((rec_uri, RICE.recipeAuthor, Literal(rec["author"].strip(), datatype=XSD.string)))
        if rec.get("date_published"):
            g.add((rec_uri, RICE.datePublished, Literal(rec["date_published"].strip(), datatype=XSD.dateTime)))
        if rec.get("description"):
            g.add((rec_uri, RICE.recipeDescription, Literal(rec["description"].strip(), lang="en")))
        if rec.get("image"):
            g.add((rec_uri, RICE.recipeImage, Literal(rec["image"].strip(), datatype=XSD.anyURI)))
        if rec.get("notes"):
            g.add((rec_uri, RICE.recipeNotes, Literal(rec["notes"].strip(), datatype=XSD.string)))
        for kw in rec.get("keywords", []) or []:
            if kw:
                g.add((rec_uri, RICE.recipeKeyword, Literal(kw.strip(), datatype=XSD.string)))
        for c in rec.get("cuisine", []) or []:
            if c:
                g.add((rec_uri, RICE.hasCuisine, ensure_named_entity(g, cuisine_cache, RICE.Cuisine, "cuisine", c, "en")))
        for cat in rec.get("course", []) or []:
            if cat:
                g.add((rec_uri, RICE.hasCategory, ensure_named_entity(g, category_cache, RICE.RecipeCategory, "cat", cat, "en")))
        for field, prop in [
            ("prep_time", RICE.prepTimeMinutes),
            ("cook_time", RICE.cookTimeMinutes),
            ("total_time", RICE.totalTimeMinutes),
        ]:
            mins = parse_iso_duration_minutes(rec.get(field))
            if mins is not None:
                g.add((rec_uri, prop, Literal(mins, datatype=XSD.nonNegativeInteger)))
        srv_num, srv_txt = parse_servings(rec.get("servings"))
        if srv_num:
            g.add((rec_uri, RICE.servings, Literal(srv_num, datatype=XSD.positiveInteger)))
        if srv_txt and not str(srv_txt).isdigit():
            g.add((rec_uri, RICE.servingsText, Literal(srv_txt, datatype=XSD.string)))
        rating_val = parse_decimal(str(rec["rating"])) if rec.get("rating") is not None else None
        if rating_val is not None:
            g.add((rec_uri, RICE.ratingValue, Literal(rating_val, datatype=XSD.decimal)))
        if rec.get("rating_count") is not None:
            g.add((rec_uri, RICE.ratingCount, Literal(int(rec["rating_count"]), datatype=XSD.nonNegativeInteger)))

        # Nutrition
        nut = rec.get("nutrition")
        if isinstance(nut, dict) and nut:
            nut_uri = DATA[f"nutrition_{rec_slug}"]
            g.add((nut_uri, RDF.type, OWL.NamedIndividual))
            g.add((nut_uri, RDF.type, RICE.NutritionInformation))
            g.add((rec_uri, RICE.hasNutrition, nut_uri))
            if nut.get("servingSize"):
                g.add((nut_uri, RICE.servingSize, Literal(str(nut["servingSize"]).strip(), datatype=XSD.string)))
            nut_map = [
                ("calories", RICE.caloriesKcal),
                ("carbohydrateContent", RICE.carbohydrateGrams),
                ("proteinContent", RICE.proteinGrams),
                ("fatContent", RICE.fatGrams),
                ("saturatedFatContent", RICE.saturatedFatGrams),
                ("transFatContent", RICE.transFatGrams),
                ("unsaturatedFatContent", RICE.unsaturatedFatGrams),
                ("cholesterolContent", RICE.cholesterolMg),
                ("sodiumContent", RICE.sodiumMg),
                ("fiberContent", RICE.fiberGrams),
                ("sugarContent", RICE.sugarGrams),
            ]
            for jkey, prop in nut_map:
                raw_n = nut.get(jkey)
                if raw_n:
                    m_num = re.search(r"\d+(?:\.\d+)?", str(raw_n))
                    if m_num:
                        g.add((nut_uri, prop, Literal(Decimal(m_num.group(0)), datatype=XSD.decimal)))

        # Ingredients (prefer structured ingredient_groups)
        usage_idx = 0
        if rec.get("ingredient_groups"):
            for grp in rec["ingredient_groups"]:
                grp_name = grp.get("group")
                for it in grp.get("items", []):
                    usage_idx += 1
                    name = (it.get("name") or it.get("text") or "").strip()
                    amt_raw = it.get("amount")
                    unit_raw = it.get("unit")
                    notes = it.get("notes")
                    qty = parse_decimal(amt_raw)
                    raw_q = amt_raw if (amt_raw and qty is None) else None
                    ctx = f"{name} {notes or ''}"
                    ing_uri = get_ingredient_uri(g, ing_cache, cultivar_rice, name, ctx, "en")
                    add_usage(
                        g, rec_uri, rec_slug, usage_idx, ing_uri, unit_cache, qty, unit_raw, raw_q, notes, grp_name
                    )
        else:
            for line in rec.get("ingredients", []):
                usage_idx += 1
                qty, unit_str, name, raw_q = parse_plain_ingredient_line(line)
                ing_uri = get_ingredient_uri(g, ing_cache, cultivar_rice, name, line, "en")
                add_usage(g, rec_uri, rec_slug, usage_idx, ing_uri, unit_cache, qty, unit_str, raw_q)

        # Preparation steps (prefer instruction_groups when available)
        step_num = 0
        if rec.get("instruction_groups"):
            for grp in rec["instruction_groups"]:
                grp_name = grp.get("group")
                for step_txt in grp.get("steps", []):
                    if step_txt and step_txt.strip():
                        step_num += 1
                        add_step(g, rec_uri, rec_slug, step_num, step_txt, "en", group=grp_name)
        else:
            for step_txt in rec.get("instructions", []):
                if step_txt and step_txt.strip():
                    step_num += 1
                    add_step(g, rec_uri, rec_slug, step_num, step_txt, "en")

    return counts


def prune_recipes_without_rice(g: Graph) -> List[str]:
    """
    Scope rule (0.4.2): the dataset contains rice recipes only (Recipe ⊑ ∃ hasIngredient.Rice).
    Remove every :Recipe with no ingredient usage pointing to a :Rice or :RiceProduct,
    together with its usages, steps and nutrition, then drop individuals left unreferenced.
    Returns the labels of the removed recipes.
    """
    rice_like = set(g.subjects(RDF.type, RICE.Rice)) | set(g.subjects(RDF.type, RICE.RiceProduct))
    removed: List[str] = []
    for rec in list(g.subjects(RDF.type, RICE.Recipe)):
        usages = set(g.subjects(RICE.isIngredientUsageOf, rec)) | set(g.objects(rec, RICE.hasIngredientUsage))
        if any(i in rice_like for u in usages for i in g.objects(u, RICE.usesIngredient)):
            continue
        removed.append(f"{rec.split('#')[-1]} ({g.value(rec, RDFS.label)})")
        owned = {rec} | usages | set(g.subjects(RICE.isPreparationStepOf, rec)) | set(g.objects(rec, RICE.hasNutrition))
        for node in owned:
            g.remove((node, None, None))
            g.remove((None, None, node))
    # Drop recipe-side individuals no longer referenced by anything
    for cls in (RICE.Ingredient, RICE.RiceProduct, RICE.Region, RICE.RecipeCategory, RICE.Cuisine, RICE.Unit):
        for ind in list(g.subjects(RDF.type, cls)):
            if (None, None, ind) not in g:
                g.remove((ind, None, None))
    return sorted(removed)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Rice Recipe Ontology ABox from genopheno/ and recipes/.")
    parser.add_argument("-o", "--out", default=os.path.join(HERE, "rice-abox.ttl"), help="Output Turtle file")
    parser.add_argument(
        "--include-non-italian",
        action="store_true",
        help="Also include recipes/giallozafferano/ricette_riso_non_italiane.json",
    )
    args = parser.parse_args()

    g = Graph()
    g.bind("", RICE)
    g.bind("data", DATA)
    g.bind("owl", OWL)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)
    g.bind("xsd", XSD)

    abox_iri = URIRef("http://example.com/rice/data")
    g.add((abox_iri, RDF.type, OWL.Ontology))
    g.add((abox_iri, OWL.imports, URIRef("http://example.com/rice")))
    g.add((abox_iri, OWL.imports, URIRef("http://example.com/rice-traits")))
    g.add((abox_iri, RDFS.label, Literal("Rice Recipe Ontology ABox", lang="en")))

    unit_cache: Dict[str, URIRef] = {}
    study_cache: Dict[str, URIRef] = {}

    cultivar_rice = build_genopheno_abox(g, unit_cache, study_cache)
    recipe_counts = build_recipes_abox(g, unit_cache, cultivar_rice, include_non_italian=args.include_non_italian)
    removed = prune_recipes_without_rice(g)

    g.serialize(destination=args.out, format="turtle")

    print(f"Wrote {args.out} ({len(g)} triples)")
    print("Recipe counts (source):", recipe_counts)
    print(f"Excluded {len(removed)} recipes without any :Rice / :RiceProduct ingredient:")
    for r in removed:
        print(f"  - {r}")
    for cls_name in [
        "Dataset",
        "Recipe",
        "Ingredient",
        "Rice",
        "RiceProduct",
        "IngredientUsage",
        "PreparationStep",
        "Variety",
        "RiceType",
        "Genotype",
        "Phenotype",
        "TraitObservation",
        "Study",
        "Unit",
        "NutritionInformation",
    ]:
        n = sum(1 for _ in g.subjects(RDF.type, RICE[cls_name]))
        print(f"  :{cls_name}: {n}")


if __name__ == "__main__":
    main()
