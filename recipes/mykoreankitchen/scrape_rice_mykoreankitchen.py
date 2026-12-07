"""Download the rice recipes from mykoreankitchen.com and save them as JSON.

maangchi.com blocks automated access, so this script uses mykoreankitchen.com
(category "Rice") instead.

For research use only: read the research-use notice in the README first.
Requests go through polite_fetch (honest User-Agent, robots.txt, delays);
set SCRAPER_CONTACT before running.

Usage: python3 scrape_rice_mykoreankitchen.py [output.json] [--delay SECONDS]
"""
import argparse
import json
import sys
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from polite_fetch import Disallowed, PoliteFetcher  # noqa: E402

BASE = "https://mykoreankitchen.com"
API = f"{BASE}/wp-json/wp/v2"


def text(el):
    return el.get_text(" ", strip=True) if el else None


def find_recipe_ld(soup):
    for script in soup.find_all("script", type="application/ld+json"):
        data = json.loads(script.string or "{}")
        nodes = data.get("@graph", [data]) if isinstance(data, dict) else data
        for n in nodes:
            t = n.get("@type")
            if t == "Recipe" or (isinstance(t, list) and "Recipe" in t):
                return n
    return None


def parse_ingredients(card):
    groups = []
    for g in card.select(".wprm-recipe-ingredient-group"):
        items = []
        for li in g.select("li.wprm-recipe-ingredient"):
            parts = {k: text(li.select_one(f".wprm-recipe-ingredient-{k}"))
                     for k in ("amount", "unit", "name", "notes")}
            full = " ".join(v for v in parts.values() if v)
            items.append({"text": full, **parts})
        groups.append({"group": text(g.select_one(".wprm-recipe-group-name")), "items": items})
    return groups


def parse_instructions(card):
    groups = []
    for g in card.select(".wprm-recipe-instruction-group"):
        steps = [text(li.select_one(".wprm-recipe-instruction-text"))
                 for li in g.select("li.wprm-recipe-instruction")]
        steps = [s for s in steps if s]
        groups.append({"group": text(g.select_one(".wprm-recipe-group-name")), "steps": steps})
    return groups


def tag_list(card, name):
    t = text(card.select_one(f".wprm-recipe-{name}"))
    return [x.strip() for x in t.split(",")] if t else []


def parse_recipe(url, html):
    soup = BeautifulSoup(html, "html.parser")
    card = soup.select_one(".wprm-recipe-container")
    ld = find_recipe_ld(soup)
    if card is None or ld is None:
        return None

    ingredient_groups = parse_ingredients(card)
    instruction_groups = parse_instructions(card)
    image = ld.get("image")
    yield_ = ld.get("recipeYield")
    return {
        "title": ld.get("name"),
        "source_url": url,
        "author": (ld.get("author") or {}).get("name"),
        "date_published": ld.get("datePublished"),
        "description": ld.get("description"),
        "course": tag_list(card, "course"),
        "cuisine": tag_list(card, "cuisine"),
        "keywords": tag_list(card, "keyword"),
        "prep_time": ld.get("prepTime"),
        "cook_time": ld.get("cookTime"),
        "total_time": ld.get("totalTime"),
        "servings": yield_[0] if isinstance(yield_, list) and yield_ else yield_,
        "image": image[0] if isinstance(image, list) and image else image,
        # flat lists, plus the grouped/structured versions as shown on the page
        "ingredients": [i["text"] for g in ingredient_groups for i in g["items"]],
        "instructions": [s for g in instruction_groups for s in g["steps"]],
        "ingredient_groups": ingredient_groups,
        "instruction_groups": instruction_groups,
        "notes": text(card.select_one(".wprm-recipe-notes")),
        "nutrition": {k: v for k, v in (ld.get("nutrition") or {}).items() if k != "@type"},
        "rating": ld.get("aggregateRating", {}).get("ratingValue"),
        "rating_count": ld.get("aggregateRating", {}).get("ratingCount"),
    }


def main(out_path, delay):
    fetcher = PoliteFetcher(BASE, delay=delay)
    cat = json.loads(fetcher.get_text(f"{API}/categories?slug=rice"))[0]
    posts = json.loads(fetcher.get_text(f"{API}/posts?categories={cat['id']}&per_page=100&_fields=link"))
    recipes = []
    for p in posts:
        url = p["link"]
        try:
            r = parse_recipe(url, fetcher.get_text(url))
        except Disallowed as e:
            print("skip", url, f"({e})")
            continue
        if r and r["ingredients"] and r["instructions"]:
            recipes.append(r)
            print("ok  ", url)
        else:
            print("skip", url, "(no recipe card)")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(recipes, f, ensure_ascii=False, indent=2)
    print(f"{len(recipes)} recipes saved to {out_path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("output", nargs="?", default="rice_recipes_mykoreankitchen.json")
    ap.add_argument("--delay", type=float, default=5.0,
                    help="minimum seconds between requests (robots.txt Crawl-delay wins if larger)")
    args = ap.parse_args()
    main(args.output, args.delay)
