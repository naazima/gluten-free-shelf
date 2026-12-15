# Gluten-Free Shelf: A Label Compiler for Gluten Safety

*Parse messy food ingredient lists into a tree, check them with a compiled, sourced rule language, and explain every verdict.*

## What it is

A label compiler for food ingredient lists, with gluten safety as its purpose. The finished system is a compiler toolchain with five parts:

- **Parser:** a real grammar turns messy ingredient lists into a tree, handling percentages, E-numbers, allergen notes like "glucose syrup (wheat)", nested compound ingredients, "Contains:" lines and "may contain" statements.
- **Rule language and compiler:** gluten rules are written in a small rule language. Each rule has a source (FDA, Celiac Disease Foundation, Coeliac UK) and a scope. A compiler turns the rules into a matcher that runs over the tree.
- **Analyzer:** proves the compiled rules are monotone, so adding an ingredient never makes a verdict safer, and reports rule conflicts or gaps instead of guessing.
- **Ambiguity resolution and evidence:** unclear or lookalike terms ("starch", "natural flavors", "dextrin", "malt" versus "maltodextrin" versus "malt vinegar") and the scope of allergen notes get a three-way outcome: safe, unsafe or unknown. Explicit precedence rules decide, unknown is never treated as safe, and every verdict cites the tree nodes and rules that produced it.
- **Seeded generator:** produces realistic, messy, made-up ingredient lists with known answers (deep nesting, percentages, E-numbers, inconsistent punctuation and capitalization, "Contains:" and "may contain" lines, and lookalikes like buckwheat, maltodextrin and "wheat-free"). The same seed always produces the same lists, so every part can be tested at scale against a built-in answer key.

It's rule-based, with no machine learning and no LLM. It rates products, not people, and always reminds users to read the label.

## Why it matters

People with celiac disease often struggle to tell whether a product is truly safe. Labels list ingredients but often don't say whether a product is certified gluten-free, and a wrong answer can affect someone's health. A strict gluten-free diet is currently the only treatment, so trustworthy, explainable information matters.

## Status

**Working today (the starting codebase, used as the test harness):**

- **Importer:** loads products in the Open Food Facts JSON Lines format into SQLite, validating UPC-A and EAN-13 barcodes and skipping bad records with a report
- **Database:** product name, brand, ingredient text, and allergen, "may contain" and label tags
- **Baseline gluten check:** a deliberately naive keyword search. It never says "safe", and it has known mistakes (buckwheat, "wheat-free", maltodextrin) that are pinned down in tests for the real engine to fix
- **Command line:** import, search and check products
- **Local web page:** search products and see ingredients, tags and the baseline verdict
- **Tests:** 26 passing (barcodes, importer, baseline, web)

**Still to build (the project milestones):**

Each milestone is one task of at least 3 hours, finished, tested and reviewed before the next.

1. Seeded generator, grammar and parser, replacing the baseline's raw keyword search with a parse tree
2. Rule language and compiler
3. Analyzer: monotonicity proof, conflicts and gaps, including rejecting a deliberately non-monotone rule
4. Ambiguity rules and evidence on every verdict
5. Evaluation against the generator's answer key, gluten-insertion tests and a hand-labeled set, plus a results page showing the tree, verdict, evidence and report

## Quick start

```bash
pip install -r requirements.txt
python scripts/make_sample.py                                  # regenerate the sample data (optional)
PYTHONPATH=src python -m gfshelf.cli import data/sample/products.jsonl
PYTHONPATH=src python -m gfshelf.cli search cookies
python -m flask --app web.app run                              # open http://127.0.0.1:5000
python -m pytest
```

## Success criteria

1. **Parsing:** at least 98% of 100,000 generated ingredient lists parse in under 60 seconds.
2. **Analyzer:** every compiled rule set is proven monotone, with zero unresolved conflicts.
3. **Analyzer check:** the analyzer rejects a deliberately non-monotone test rule, such as one where a "gluten-free" word cancels a wheat match.
4. **Gluten-insertion tests:** inserting a gluten term at 10,000 random positions, nesting levels and wordings never produces a "safe" verdict.
5. **Answer-key agreement:** verdicts agree with the generator's ground truth on at least 99% of lists, and every disagreement is logged and categorized.
6. **Accuracy while strict:** at most 5% of 300 hand-written, truly gluten-free ingredient lists, modeled on real label patterns, are flagged unsafe or unknown.
7. **Baseline fixed:** every known baseline mistake (buckwheat, "wheat-free", maltodextrin) is handled correctly.

## Project layout

```
src/gfshelf/    barcode.py, db.py, importer.py, baseline.py, cli.py
web/            Flask app and templates
tests/          pytest tests
data/sample/    25 fictional sample products (plus 2 broken records)
scripts/        make_sample.py
```

## Stack

Python, SQLite, Flask with plain HTML templates, and pytest. Runs locally, with no GPU, no ML, no live data and no internet connection.

## Rule sources

Gluten rules will be based on guidance from the U.S. FDA gluten-free labeling rule, the Celiac Disease Foundation and Coeliac UK. Each rule will record its source.

## Data and disclaimer

All data in this project is **made up**. The sample products in `data/sample/` are fictional, and their barcodes use the GS1 "restricted circulation" prefix 200, which is never assigned to real retail products. Test data at scale comes from the seeded generator, not from real product databases, so the project works fully offline. The importer accepts the [Open Food Facts](https://world.openfoodfacts.org) JSON Lines format, but no Open Food Facts data is included or required.

This tool doesn't give medical advice. Always read the product label.

## How this codebase was made

The starting codebase (importer, database, baseline check, command line, web page and tests) was written with the help of Claude, before any work in the Realistic Coding Sessions program.

## License

MIT
