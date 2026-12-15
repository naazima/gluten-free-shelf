"""Generate the sample dataset in data/sample/products.jsonl.

All products are FICTIONAL. Barcodes use the GS1 "restricted circulation"
prefix 200, which is reserved for in-store use and never assigned to real
retail products, so these codes can't collide with real ones.

The ingredient lists are written in Open Food Facts style and include tricky
cases (buckwheat, maltodextrin, nested brackets, "may contain", gluten-free
oats) that the naive baseline gets wrong on purpose.

Usage: python scripts/make_sample.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from gfshelf.barcode import compute_check_digit  # noqa: E402

BRAND = "Sample Kitchen (fictional)"

PRODUCTS = [
    # (name, ingredients_text, allergens_tags, traces_tags, labels_tags)
    ("Classic White Bread",
     "Wheat flour, water, yeast, salt, vegetable oil (rapeseed), sugar.",
     ["en:gluten"], [], []),
    ("Multigrain Loaf",
     "Wholegrain wheat flour, water, rye flour, barley flakes, sunflower seeds, salt, yeast.",
     ["en:gluten"], [], []),
    ("Gluten-Free Sandwich Bread",
     "Water, rice flour, tapioca starch, potato starch, egg whites, sunflower oil, psyllium husk, salt, yeast.",
     ["en:eggs"], [], ["en:gluten-free"]),
    ("Buckwheat Pancake Mix",
     "Buckwheat flour, rice flour, baking powder (sodium bicarbonate, monocalcium phosphate), salt.",
     [], [], ["en:gluten-free"]),
    ("Chocolate Chip Cookies",
     "Flour (wheat, malted barley), sugar, chocolate chips 18% (sugar, cocoa mass, cocoa butter, emulsifier: soy lecithin), butter, eggs, salt.",
     ["en:gluten", "en:milk", "en:eggs", "en:soybeans"], [], []),
    ("Rice Crackers",
     "Rice 92%, sunflower oil, salt.",
     [], ["en:gluten"], []),
    ("Corn Tortilla Chips",
     "Corn, vegetable oil, salt. May contain wheat.",
     [], ["en:gluten"], []),
    ("Strawberry Yogurt",
     "Milk, strawberries 10%, sugar, modified starch, natural flavors, cultures.",
     ["en:milk"], [], []),
    ("Sports Drink Powder",
     "Sugar, maltodextrin, citric acid, sodium citrate, natural flavors, colour (E160a).",
     [], [], []),
    ("Malt Vinegar Crisps",
     "Potatoes, sunflower oil, malt vinegar powder (barley malt vinegar, maltodextrin), salt, citric acid.",
     ["en:gluten"], [], []),
    ("Gluten-Free Rolled Oats",
     "Gluten-free oats 100%.",
     [], [], ["en:gluten-free"]),
    ("Porridge Oats",
     "Oats 100%. Packed in a facility that also handles wheat.",
     [], ["en:gluten"], []),
    ("Spelt Pasta",
     "Spelt flour 100%.",
     ["en:gluten"], [], []),
    ("Brown Rice Pasta",
     "Brown rice flour, water.",
     [], [], ["en:gluten-free"]),
    ("Soy Sauce",
     "Water, soybeans, wheat, salt.",
     ["en:gluten", "en:soybeans"], [], []),
    ("Tamari (Wheat-Free Soy Sauce)",
     "Water, soybeans, salt, alcohol. Wheat-free.",
     ["en:soybeans"], [], ["en:gluten-free"]),
    ("Chicken Stock Cube",
     "Salt, glucose syrup (wheat), palm fat, yeast extract, chicken fat 4%, onion powder, spices.",
     ["en:gluten"], [], []),
    ("Plain Potato Chips",
     "Potatoes, sunflower oil, salt.",
     [], [], []),
    ("Vegetable Soup",
     "Water, carrots, potatoes, onions, celery, thickener (wheat flour), salt, herbs.",
     ["en:gluten", "en:celery"], [], []),
    ("Seitan Strips",
     "Seitan (wheat gluten, water), soy sauce (water, soybeans, wheat, salt), spices.",
     ["en:gluten", "en:soybeans"], [], []),
    ("Fruit Muesli",
     "Oat flakes 55%, raisins, dried apple, wheat flakes, hazelnuts. May contain other nuts.",
     ["en:gluten", "en:nuts"], ["en:nuts"], []),
    ("Corn Flakes",
     "Maize, sugar, barley malt extract, salt.",
     ["en:gluten"], [], []),
    ("Dark Chocolate Bar",
     "Cocoa mass, sugar, cocoa butter, emulsifier (soy lecithin), vanilla extract. May contain milk.",
     ["en:soybeans"], ["en:milk"], []),
    ("Quinoa Salad Kit",
     "Cooked quinoa 60%, chickpeas, red pepper, dressing (olive oil, lemon juice, salt).",
     [], [], []),
    ("Mystery Snack Bar",
     "",
     [], [], []),
]

# A few deliberately broken records so the importer's skip logic is visible.
BROKEN_RECORDS = [
    {"code": "1234567890123", "product_name": "Bad Check Digit Bar", "ingredients_text": "Sugar."},
    {"code": "VALID_CODE_999", "product_name": "", "ingredients_text": "Salt."},
]


def make_code(index: int) -> str:
    body = f"200{index:09d}"  # 12 digits, restricted-circulation prefix
    return body + str(compute_check_digit(body))


def main() -> None:
    out = Path(__file__).resolve().parent.parent / "data" / "sample" / "products.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        for i, (name, ingredients, allergens, traces, labels) in enumerate(PRODUCTS, start=1):
            record = {
                "code": make_code(i),
                "product_name": name,
                "brands": BRAND,
                "ingredients_text": ingredients,
                "allergens_tags": allergens,
                "traces_tags": traces,
                "labels_tags": labels,
            }
            fh.write(json.dumps(record) + "\n")
        for record in BROKEN_RECORDS:
            record = dict(record)
            if record["code"] == "VALID_CODE_999":
                record["code"] = make_code(999)  # valid barcode, missing name
            fh.write(json.dumps(record) + "\n")
    print(f"Wrote {len(PRODUCTS)} products and {len(BROKEN_RECORDS)} broken records to {out}")


if __name__ == "__main__":
    main()
