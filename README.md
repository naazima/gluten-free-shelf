# Gluten-Free Shelf: A Label Compiler for Gluten Safety

*Parse real food ingredient lists into a tree, apply sourced gluten rules, and explain every verdict.*

## What it is

A label compiler for food ingredient lists, with gluten safety as its purpose. A real grammar parses messy ingredient lists, including percentages, E-numbers, allergen notes like "glucose syrup (wheat)", nested compound ingredients and "may contain" statements, into a tree. Gluten rules based on published guidance run on that tree, and every verdict cites the exact parts of the list that triggered it.

It's rule-based, with no machine learning and no LLM. It rates products, not people, and always reminds users to read the label.

## Why it matters

People with celiac disease often struggle to tell whether a product is truly safe. Labels list ingredients but often don't say whether a product is certified gluten-free, and a wrong answer can affect someone's health. A strict gluten-free diet is currently the only treatment, so trustworthy, explainable information matters.

## The hard problem

Parsing real, messy Open Food Facts ingredient lists at scale while staying strict *and* accurate: never marking gluten as safe, and not flagging safe products as risky.

## Success criteria

1. **Parsing:** at least 98% of 100,000 Open Food Facts ingredient lists parse without errors in under 60 seconds (or the largest subset that fits the upload limit, with the size stated).
2. **Reference agreement:** at least 95% agreement with Open Food Facts gluten allergen tags, with 200 disagreements hand-checked and categorized.
3. **Mutation tests:** inserting a gluten term at 10,000 random positions, nesting levels and wordings never produces a "safe" verdict.
4. **Monotonicity:** adding any ingredient to a list never makes its verdict safer.
5. **Accuracy while strict:** on 300 hand-labeled, truly gluten-free products, at most 5% are flagged risky.

## Stages

1. Importer for an Open Food Facts subset
2. Ingredient grammar and parser (percentages, E-numbers, nesting)
3. Gluten rules on the parsed tree, with sources and evidence
4. Reference comparison, mutation tests and monotonicity tests
5. Hand-labeled accuracy set and disagreement review
6. Localhost page showing the parsed tree with evidence highlighted, the verdict, and a results report

## Stack

Python for the parser and rules engine, pytest for tests, SQLite for the product subset, and FastAPI or Flask serving a plain HTML and JavaScript page. Runs locally, with no GPU, no ML, no live data and no internet connection.

## Rule sources

Gluten rules are based on guidance from the U.S. FDA gluten-free labeling rule, the Celiac Disease Foundation and Coeliac UK. Each rule notes its source.

## Data and disclaimer

Product data comes from [Open Food Facts](https://world.openfoodfacts.org) under the Open Database License (ODbL). Only a subset is used, and the full data files aren't committed to this repository.

This tool doesn't give medical advice. Always read the product label.

## Status

Planning stage. The engine is new code, to be built and tested one stage at a time.

## License

MIT
