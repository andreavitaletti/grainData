"""Download the rice recipes from kfoodarchive.com and save them as JSON.

For research use only: read the research-use notice in the README first.
Requests go through polite_fetch (honest User-Agent, robots.txt, delays);
set SCRAPER_CONTACT before running.

Usage: python3 scrape_rice_kfoodarchive.py [output.json] [--delay SECONDS]
"""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from polite_fetch import Disallowed, PoliteFetcher  # noqa: E402

BASE = "https://kfoodarchive.com"
LIST_URL = f"{BASE}/en/recipes?category=rice"


def visible_lines(html):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S)
    t = re.sub(r"<[^>]+>", "\n", t)
    return [l.strip() for l in t.splitlines() if l.strip()]


def parse_recipe(url, html):
    recipe = None
    for block in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        data = json.loads(block)
        if data.get("@type") == "Recipe":
            recipe = data
    if recipe is None:
        return None

    lines = visible_lines(html)
    korean_name = difficulty = None
    if recipe["name"] in lines:
        i = lines.index(recipe["name"])
        if re.search(r"[가-힣]", lines[i - 1]):
            korean_name = lines[i - 1]
    if "Difficulty" in lines:
        difficulty = lines[lines.index("Difficulty") + 1]

    return {
        "title": recipe["name"],
        "korean_name": korean_name,
        "source_url": url,
        "description": recipe.get("description"),
        "category": recipe.get("recipeCategory"),
        "cuisine": recipe.get("recipeCuisine"),
        "difficulty": difficulty,
        "prep_time": recipe.get("prepTime"),
        "cook_time": recipe.get("cookTime"),
        "total_time": recipe.get("totalTime"),
        "servings": recipe.get("recipeYield"),
        "image": urljoin(BASE, recipe["image"]) if recipe.get("image") else None,
        "ingredients": recipe.get("recipeIngredient", []),
        "instructions": [
            {
                "step": s.get("position"),
                "text": s.get("text"),
                "image": urljoin(BASE, s["image"]) if s.get("image") else None,
            }
            for s in recipe.get("recipeInstructions", [])
        ],
    }


def main(out_path, delay):
    fetcher = PoliteFetcher(BASE, delay=delay)
    listing = fetcher.get_text(LIST_URL)
    slugs = sorted(set(re.findall(r'href="/en/recipes/([a-z0-9-]+)"', listing)))
    recipes = []
    for slug in slugs:
        url = f"{BASE}/en/recipes/{slug}"
        try:
            r = parse_recipe(url, fetcher.get_text(url))
        except Disallowed as e:
            print("skip", slug, f"({e})")
            continue
        # the listing page also links to popular recipes from other categories
        if r and r["category"] == "rice":
            recipes.append(r)
            print("ok  ", slug)
        else:
            print("skip", slug)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(recipes, f, ensure_ascii=False, indent=2)
    print(f"{len(recipes)} recipes saved to {out_path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("output", nargs="?", default="rice_recipes_kfoodarchive.json")
    ap.add_argument("--delay", type=float, default=5.0,
                    help="minimum seconds between requests (robots.txt Crawl-delay wins if larger)")
    args = ap.parse_args()
    main(args.output, args.delay)
