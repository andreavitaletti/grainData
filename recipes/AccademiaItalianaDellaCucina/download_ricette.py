#!/usr/bin/env python3
"""
Scraper for https://www.accademiaitalianadellacucina.it/it/ricette

The listing view only exposes name/region/category (no links to detail
pages), so for each recipe we:
  1. guess the detail-page slug from its name (Drupal/Pathauto style
     transliteration) and try https://.../ricette/ricetta/<slug>
  2. if that doesn't resolve to a matching recipe node, fall back to the
     site's search to find the real URL

Output: a JSON array of {name, region, category, ingredients, process, url}.

For research use only: read the research-use notice in the README first.
Requests go through polite_fetch (honest User-Agent, robots.txt, delays);
set SCRAPER_CONTACT before running.

Usage:
    python3 download_ricette.py -o ricette.json --delay 10
    python3 download_ricette.py -o ricette.json --delay 10 --limit 50   # smoke test
Resuming:
    just re-run with the same -o file; recipes already present (matched by
    name+region) are skipped.
"""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from polite_fetch import Disallowed, PoliteFetcher, Response  # noqa: E402

BASE = "https://www.accademiaitalianadellacucina.it"
LIST_URL = BASE + "/it/ricette"
DETAIL_URL = BASE + "/ricette/ricetta/{slug}"
SEARCH_URLS = [BASE + "/search/node/{q}", BASE + "/it/search/node/{q}"]

APOSTROPHES = "’‘'`"


def slugify(name: str) -> str:
    text = name.lower()
    for ap in APOSTROPHES:
        text = text.replace(ap, "")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = text.strip("-")
    text = re.sub(r"-{2,}", "-", text)
    return text


def get(session: PoliteFetcher, url: str, delay: float):
    """Fetch through the polite fetcher; the delay is enforced there (delay is kept for the call sites)."""
    try:
        return session.get(url)
    except Disallowed as e:
        print(f"SKIPPED: {e}", file=sys.stderr)
        return Response(403, "", url)


def fetch_listing(session: PoliteFetcher, delay: float):
    """Yield (name, region, category) tuples from every page of the listing view."""
    page = 0
    seen_first_row = None
    while True:
        url = LIST_URL if page == 0 else f"{LIST_URL}?page={page}"
        resp = get(session, url, delay)
        if resp.status_code != 200:
            break
        soup = BeautifulSoup(resp.text, "html.parser")
        rows = soup.select("tbody > tr")
        if not rows:
            break
        first_row_text = rows[0].get_text(strip=True)
        if first_row_text == seen_first_row:
            # pagination looped back (past the last real page) -> stop
            break
        seen_first_row = first_row_text

        got_any = False
        for tr in rows:
            cells = tr.find_all("td")
            if len(cells) < 3:
                continue
            name = cells[0].get_text(strip=True)
            region = cells[1].get_text(strip=True)
            category = cells[2].get_text(strip=True)
            if name:
                got_any = True
                yield name, region, category
        if not got_any:
            break
        page += 1


def parse_recipe_page(html: str, expected_name: str):
    """Return dict with region/category/ingredients/process if this HTML is a
    matching recipe node, else None."""
    soup = BeautifulSoup(html, "html.parser")
    article = soup.select_one("article.node-ricetta")
    if not article:
        return None

    title_el = article.select_one('span[property="dc:title"]') or soup.select_one("h1.page-header")
    title = (title_el.get("content") if title_el and title_el.has_attr("content")
             else title_el.get_text(strip=True) if title_el else "")
    if title.strip().casefold() != expected_name.strip().casefold():
        return None

    def field_text(field_class):
        el = article.select_one(f".field-name-{field_class} .field-item")
        return el.get_text(strip=True) if el else ""

    def field_lines(field_class):
        el = article.select_one(f".field-name-{field_class} .field-item")
        if not el:
            return []
        for br in el.find_all("br"):
            br.replace_with("\n")
        lines = [ln.strip() for ln in el.get_text().split("\n")]
        return [ln for ln in lines if ln]

    region = field_text("field-regioni")
    category = field_text("field-categoria-ricetta")
    ingredients = field_lines("field-ingredienti")

    body_el = article.select_one(".field-name-body .field-item")
    process = ""
    if body_el:
        paragraphs = [p.get_text(" ", strip=True) for p in body_el.find_all("p")]
        paragraphs = [p for p in paragraphs if p]
        process = "\n\n".join(paragraphs) if paragraphs else body_el.get_text("\n", strip=True)

    return {
        "region": region,
        "category": category,
        "ingredients": ingredients,
        "process": process,
    }


def find_via_search(session: PoliteFetcher, name: str, delay: float):
    """Fall back to the site's search to locate a recipe's detail URL."""
    q = quote(name)
    for tmpl in SEARCH_URLS:
        url = tmpl.format(q=q)
        resp = get(session, url, delay)
        if resp.status_code != 200:
            continue
        candidates = re.findall(r'href="([^"]*?/ricette/ricetta/[^"#?]+)"', resp.text)
        seen = []
        for c in candidates:
            full = c if c.startswith("http") else BASE + c
            if full not in seen:
                seen.append(full)
        for url_candidate in seen:
            resp2 = get(session, url_candidate, delay)
            if resp2.status_code != 200:
                continue
            parsed = parse_recipe_page(resp2.text, name)
            if parsed:
                return url_candidate, parsed
    return None, None


def resolve_recipe(session: PoliteFetcher, name: str, delay: float):
    slug = slugify(name)
    url = DETAIL_URL.format(slug=slug)
    resp = get(session, url, delay)
    if resp.status_code == 200:
        parsed = parse_recipe_page(resp.text, name)
        if parsed:
            return url, parsed
    return find_via_search(session, name, delay)


def load_existing(path: str):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        keys = {(r["name"], r["region"]) for r in data}
        return data, keys
    except (FileNotFoundError, json.JSONDecodeError):
        return [], set()


def save(path: str, data: list):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    import os
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-o", "--output", default="ricette.json", help="output JSON file (also used to resume)")
    ap.add_argument("--delay", type=float, default=10.0, help="minimum seconds between requests (robots.txt Crawl-delay wins if larger)")
    ap.add_argument("--limit", type=int, default=None, help="stop after N recipes (for testing)")
    ap.add_argument("--save-every", type=int, default=10, help="write output to disk every N recipes")
    args = ap.parse_args()

    session = PoliteFetcher(BASE, delay=args.delay)
    data, done_keys = load_existing(args.output)
    print(f"Resuming with {len(data)} recipes already saved." if data else "Starting fresh.", file=sys.stderr)

    count_new = 0
    try:
        for name, region, category in fetch_listing(session, args.delay):
            if (name, region) in done_keys:
                continue
            if args.limit is not None and count_new >= args.limit:
                break

            url, parsed = resolve_recipe(session, name, args.delay)
            if not parsed:
                print(f"UNRESOLVED: {name} ({region})", file=sys.stderr)
                record = {
                    "name": name,
                    "region": region,
                    "category": category,
                    "ingredients": [],
                    "process": "",
                    "url": None,
                }
            else:
                record = {
                    "name": name,
                    "region": parsed["region"] or region,
                    "category": parsed["category"] or category,
                    "ingredients": parsed["ingredients"],
                    "process": parsed["process"],
                    "url": url,
                }
                print(f"OK: {name} ({region}) -> {url}", file=sys.stderr)

            data.append(record)
            done_keys.add((name, region))
            count_new += 1

            if count_new % args.save_every == 0:
                save(args.output, data)
    finally:
        save(args.output, data)
        print(f"Saved {len(data)} recipes total to {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
