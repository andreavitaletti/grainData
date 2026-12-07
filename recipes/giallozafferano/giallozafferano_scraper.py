#!/usr/bin/env python3
"""Download rice recipes from GialloZafferano (ricette.giallozafferano.it) and save them as JSON.

For research use only: read the research-use notice in the README first.
Requests go through polite_fetch (honest User-Agent, robots.txt, delays, stop
on HTTP 429/503); set SCRAPER_CONTACT before running.

How it works:
1. Recipe URLs are taken from the recipe sitemap that GialloZafferano declares
   in its robots.txt (https://ricette.giallozafferano.it/sitemap/ricette.xml),
   or from a text file with one URL per line (--urls).
2. Each recipe page is parsed from its schema.org/Recipe JSON-LD block, with
   ingredient/quantity pairs taken from the page's ingredient list markup
   (.gz-list-ingredients .gz-ingredient), and an HTML fallback for the steps.
3. Only rice recipes are kept, with the same rule as extract_rice.py (at least
   one rice-grain ingredient; rice flour, rice vinegar etc. do not count),
   unless --all is given.

Output: a JSON array of {title, url, source_id, category, servings, prep_time,
cook_time, total_time, ingredients: [{ingredient, quantity}], preparation}
(quantity is "" when the page gives none),
the format read by build_abox.py. source_id is the page name in the URL
(e.g. "Arancini-di-riso"); the older dataset used numeric ids instead.

The download is resumable: re-run with the same -o file and pages already
saved are skipped.

Usage:
    export SCRAPER_CONTACT="https://your.university.page/"
    python3 giallozafferano_scraper.py -o ricette_riso_scaricate.json --limit 20   # smoke test
    python3 giallozafferano_scraper.py -o ricette_riso_scaricate.json
    python3 giallozafferano_scraper.py --urls my_urls.txt -o out.json
    python3 giallozafferano_scraper.py --url-filter "ris[oi]|arancin|suppl" -o out.json

A full run reads every recipe in the sitemap (several thousand pages, at
least --delay seconds apart: many hours). --url-filter restricts the pages
fetched to URLs matching a regular expression; it is faster but misses rice
recipes whose name does not mention rice (e.g. Sartù, Supplì).

Requires: pip install beautifulsoup4
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from polite_fetch import Disallowed, PoliteFetcher  # noqa: E402
from extract_rice import is_rice_recipe  # noqa: E402

BASE = "https://ricette.giallozafferano.it"
SITEMAP = BASE + "/sitemap/ricette.xml"
RECIPE_URL = re.compile(r"^https?://ricette\.giallozafferano\.it/[^/?#]+\.html$")


@dataclass
class Recipe:
    url: str
    title: str | None = None
    category: str | None = None
    servings: str | None = None
    prep_time: str | None = None
    cook_time: str | None = None
    total_time: str | None = None
    ingredients: list[dict[str, str]] = field(default_factory=list)
    steps: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "url": self.url,
            "source_id": source_id(self.url),
            "category": self.category,
            "servings": self.servings,
            "prep_time": self.prep_time,
            "cook_time": self.cook_time,
            "total_time": self.total_time,
            "ingredients": self.ingredients,
            "preparation": " ".join(self.steps),
        }


def source_id(url: str) -> str:
    return Path(urlsplit(url).path).stem


# --------------------------------------------------------------------------- parsing

def _find_recipe_jsonld(soup: BeautifulSoup) -> dict | None:
    for script in soup.find_all("script", type="application/ld+json"):
        if not script.string:
            continue
        try:
            data = json.loads(script.string)
        except json.JSONDecodeError:
            continue
        candidates = data if isinstance(data, list) else [data]
        expanded = []
        for c in candidates:  # the Recipe may be nested in an @graph array
            if isinstance(c, dict) and "@graph" in c:
                expanded.extend(c["@graph"])
            else:
                expanded.append(c)
        for item in expanded:
            if not isinstance(item, dict):
                continue
            types = item.get("@type")
            if "Recipe" in (types if isinstance(types, list) else [types]):
                return item
    return None


def _normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _text(value) -> str | None:
    """schema.org fields are sometimes a string, sometimes {"@type":..,"name":..} or a list."""
    if value is None:
        return None
    if isinstance(value, dict):
        return value.get("name")
    if isinstance(value, list):
        parts = [_text(v) for v in value]
        return ", ".join(p for p in parts if p) or None
    return str(value).strip()


def _clean_instruction_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [s.strip() for s in re.split(r"\n+", value) if s.strip()]
    steps: list[str] = []
    for item in value if isinstance(value, list) else [value]:
        if isinstance(item, dict):
            if item.get("@type") == "HowToSection":
                steps.extend(_clean_instruction_list(item.get("itemListElement")))
            else:
                text = item.get("text") or item.get("name")
                if text:
                    steps.append(_normalize_whitespace(text))
        elif isinstance(item, str):
            steps.append(item.strip())
    return steps


def parse_ingredients_from_html(soup: BeautifulSoup) -> list[dict[str, str]]:
    """Ingredient/quantity pairs from the ingredient list markup:

        <dd class="gz-ingredient"><a ...>Spaghetti</a> <span>320 g</span></dd>

    The quantity is the nested <span>; the name is the remaining text.
    """
    container = soup.select_one(".gz-list-ingredients") or soup
    ingredients: list[dict[str, str]] = []
    for item in container.select(".gz-ingredient"):
        span = item.find("span")
        quantity = _normalize_whitespace(span.get_text(" ", strip=True)) if span else None
        name_parts = []
        for content in item.contents:
            if content is span:
                continue
            text = content.get_text(" ", strip=True) if hasattr(content, "get_text") else str(content).strip()
            if text:
                name_parts.append(text)
        name = _normalize_whitespace(" ".join(name_parts))
        if name:
            ingredients.append({"ingredient": name, "quantity": quantity or ""})
    return ingredients


def parse_steps_from_html(soup: BeautifulSoup) -> list[str]:
    return [_normalize_whitespace(p.get_text(" ", strip=True))
            for p in soup.select(".gz-content-recipe-step p") if p.get_text(strip=True)]


def parse_recipe(html: str, url: str) -> Recipe:
    soup = BeautifulSoup(html, "html.parser")
    recipe = Recipe(url=url)
    ld = _find_recipe_jsonld(soup)
    if ld:
        recipe.title = _text(ld.get("name"))
        recipe.category = _text(ld.get("recipeCategory"))
        recipe.servings = _text(ld.get("recipeYield"))
        recipe.prep_time = ld.get("prepTime")
        recipe.cook_time = ld.get("cookTime")
        recipe.total_time = ld.get("totalTime")
        recipe.steps = _clean_instruction_list(ld.get("recipeInstructions"))
        # JSON-LD ingredients are free text ("320 g di spaghetti") without a separate quantity
        recipe.ingredients = [{"ingredient": _text(i), "quantity": ""}
                              for i in ld.get("recipeIngredient", []) if _text(i)]
    else:
        h1 = soup.select_one("h1")
        recipe.title = h1.get_text(strip=True) if h1 else None
    # prefer the HTML ingredient/quantity pairs, and HTML steps when JSON-LD has none
    recipe.ingredients = parse_ingredients_from_html(soup) or recipe.ingredients
    if not recipe.steps:
        recipe.steps = parse_steps_from_html(soup)
    return recipe


# --------------------------------------------------------------------------- discovery

def sitemap_urls(fetcher: PoliteFetcher, sitemap_url: str, seen: set | None = None) -> list[str]:
    """All page URLs in a sitemap, following sitemap indexes."""
    seen = seen if seen is not None else set()
    if sitemap_url in seen:
        return []
    seen.add(sitemap_url)
    text = fetcher.get_text(sitemap_url)
    locs = re.findall(r"<loc>\s*(.*?)\s*</loc>", text, re.S)
    if "<sitemapindex" in text:
        urls: list[str] = []
        for loc in locs:
            urls.extend(sitemap_urls(fetcher, loc, seen))
        return urls
    return locs


# --------------------------------------------------------------------------- run

def load_existing(path: str):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = []
    done_path = path + ".done"
    try:
        with open(done_path, encoding="utf-8") as f:
            done = {line.strip() for line in f if line.strip()}
    except FileNotFoundError:
        done = set()
    return data, done | {r["url"] for r in data}


def save(path: str, data: list):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-o", "--output", default="ricette_riso_scaricate.json",
                    help="output JSON file (also used to resume)")
    ap.add_argument("--urls", help="text file with one recipe URL per line, instead of the sitemap")
    ap.add_argument("--sitemap", default=SITEMAP, help="sitemap to read recipe URLs from")
    ap.add_argument("--url-filter", help="only fetch recipe URLs matching this regular expression")
    ap.add_argument("--all", action="store_true", help="keep every recipe, not only rice recipes")
    ap.add_argument("--delay", type=float, default=5.0,
                    help="minimum seconds between requests (robots.txt Crawl-delay wins if larger)")
    ap.add_argument("--limit", type=int, help="stop after fetching N recipe pages (for testing)")
    ap.add_argument("--save-every", type=int, default=10, help="write output to disk every N pages")
    args = ap.parse_args()

    fetcher = PoliteFetcher(BASE, delay=args.delay)
    if args.urls:
        with open(args.urls, encoding="utf-8") as f:
            urls = [u.strip() for u in f if u.strip() and not u.startswith("#")]
    else:
        urls = sitemap_urls(fetcher, args.sitemap)
    urls = sorted({u for u in urls if RECIPE_URL.match(u)})
    if args.url_filter:
        rx = re.compile(args.url_filter, re.IGNORECASE)
        urls = [u for u in urls if rx.search(u)]

    data, done = load_existing(args.output)
    todo = [u for u in urls if u not in done]
    print(f"{len(urls)} recipe URLs, {len(urls) - len(todo)} already done, {len(todo)} to fetch",
          file=sys.stderr)

    fetched = kept = 0
    try:
        with open(args.output + ".done", "a", encoding="utf-8") as done_log:
            for url in todo:
                if args.limit is not None and fetched >= args.limit:
                    break
                try:
                    resp = fetcher.get(url)
                except Disallowed as e:
                    print(f"SKIPPED: {e}", file=sys.stderr)
                    continue
                fetched += 1
                if resp.status_code != 200:
                    print(f"HTTP {resp.status_code}: {url}", file=sys.stderr)
                    continue
                rec = parse_recipe(resp.text, url).to_dict()
                done_log.write(url + "\n")
                done_log.flush()
                if rec["title"] and (args.all or is_rice_recipe(rec)):
                    data.append(rec)
                    kept += 1
                    print(f"OK: {rec['title']} -> {url}", file=sys.stderr)
                if fetched % args.save_every == 0:
                    save(args.output, data)
    finally:
        save(args.output, data)
        print(f"Fetched {fetched} pages, kept {kept}; {len(data)} recipes in {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
