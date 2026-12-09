# Gluten-Free Shelf: Safe Picks, Fair Prices

*A celiac shopper scans a barcode and instantly sees whether it's truly safe, and where it's cheapest, with the reason why.*

## What it is

A local website for gluten-free shoppers, especially people with celiac disease. Enter or scan a product's barcode to see:

- **A safety badge** (certified gluten-free, likely safe, risky, or not verified) with the reasons behind it
- **A store-by-store price table** with unit prices, comparing the same product in the same size
- **A "why it costs more here" panel** explaining price differences between stores

## Why it matters

Many product labels list ingredients but don't say whether the product is certified gluten-free. Even when ingredients look safe, a product made in a facility that also processes wheat can be cross-contaminated, which matters for people with celiac disease. A strict gluten-free diet is currently the only treatment, so trustworthy product information is essential.

## Success criteria

1. **Safety:** on 500 hand-labeled products, zero gluten-containing products are marked safe, with at least 95% of verdicts correct overall.
2. **Matching:** with barcodes hidden, 50,000 product listings are matched with at least 98% precision against the true barcodes.
3. **Prices:** the explainer recovers planted price causes in at least 95% of 10,000 simulated price gaps.
4. **Speed:** barcode search answers in under 50 ms.

## Stages

1. Importer and UPC/EAN barcode validation
2. Rule-based gluten-risk engine (ingredients, certification labels, "may contain" warnings)
3. Product matcher for listings without barcodes
4. Seeded price simulator for 10 stores over one year
5. Price explainer
6. Localhost website and end-to-end tests

## Stack

Python, pytest, SQLite, FastAPI, and plain HTML and JavaScript. Runs locally, with no GPU and no machine learning.

## Data and disclaimer

Product data comes from [Open Food Facts](https://world.openfoodfacts.org) under the Open Database License (ODbL). Store prices are simulated sample data, not real prices. Brand names appear only to identify products.

This tool doesn't give medical advice. Always check the product label.

## Status

Planning stage. Stages will be built and tested one at a time.

## License

MIT
