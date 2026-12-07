"""Extract rice recipes from data/all_recipes_combined.json.

A recipe is considered a rice recipe when at least one of its ingredients is
rice grain itself (e.g. "Riso Carnaroli", "Riso Basmati", "Riso nero Venere").
Rice derivatives such as "Farina di riso", "Aceto di riso", "Latte di riso",
"Amido di riso", "Spaghetti di riso" are ignored by default, so that e.g. a
gluten-free cake made with rice flour is not counted as a rice dish.
Use --include-derivatives to keep those too.

Usage:
    python rice/extract_rice.py
    python rice/extract_rice.py --input data/all_recipes_combined.json \
                                --output rice/rice_recipes.json \
                                --include-derivatives
"""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = ROOT / "data" / "all_recipes_combined.json"
DEFAULT_OUTPUT = ROOT / "rice" / "rice_recipes.json"

# Ingredient is rice grain or a ready risotto ("Riso Carnaroli", "Risotto allo zafferano")
RICE_GRAIN = re.compile(r"^\s*(riso|risott[oi])\b", re.IGNORECASE)
# Any ingredient mentioning rice (includes derivatives: farina di riso, ...)
RICE_ANY = re.compile(r"\b(ris[oi]|risott[oi])\b", re.IGNORECASE)


def rice_ingredients(recipe, include_derivatives=False):
    """Return the list of rice ingredients of a recipe."""
    pattern = RICE_ANY if include_derivatives else RICE_GRAIN
    return [
        ing["ingredient"]
        for ing in recipe.get("ingredients", [])
        if pattern.search(ing.get("ingredient", ""))
    ]


def is_rice_recipe(recipe, include_derivatives=False):
    """A recipe is about rice if it uses rice as an ingredient, or if its
    title mentions rice and it does not use only rice derivatives
    (e.g. "Riso rosso e cereali..." lists just "Mix di cereali", whereas
    "Torta con farina di riso" is excluded)."""
    if rice_ingredients(recipe, include_derivatives):
        return True
    if RICE_ANY.search(recipe.get("title", "")):
        return not rice_ingredients(recipe, include_derivatives=True)
    return False


def extract_rice(recipes, include_derivatives=False):
    """Return the recipes about rice."""
    return [r for r in recipes if is_rice_recipe(r, include_derivatives)]


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--include-derivatives", action="store_true",
                        help="also keep recipes using rice flour, rice vinegar, rice milk, ...")
    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as f:
        recipes = json.load(f)

    rice = extract_rice(recipes, args.include_derivatives)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(rice, f, ensure_ascii=False, indent=4)

    print(f"{len(rice)} rice recipes out of {len(recipes)} -> {args.output}")
    counts = Counter(i for r in rice for i in set(rice_ingredients(r, args.include_derivatives)))
    print("Rice ingredients used:")
    for name, n in counts.most_common():
        print(f"  {n:4d}  {name}")


if __name__ == "__main__":
    main()
