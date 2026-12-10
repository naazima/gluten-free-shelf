# Gluten-Free Shelf: A Label Compiler for Gluten Safety

*Parse real food ingredient lists into a tree, check them with a compiled, sourced rule language, and explain every verdict.*

## What it is

A label compiler for food ingredient lists, with gluten safety as its purpose. It has four parts:

- **Parser:** a real grammar turns messy ingredient lists into a tree, handling percentages, E-numbers, allergen notes like "glucose syrup (wheat)", nested compound ingredients, "Contains:" lines and "may contain" statements.
- **Rule language and compiler:** gluten rules are written in a small rule language. Each rule has a source (FDA, Celiac Disease Foundation, Coeliac UK) and a scope. A compiler turns the rules into a matcher that runs over the tree.
- **Analyzer:** proves the compiled rules are monotone, so adding an ingredient never makes a verdict safer, and reports rule conflicts or gaps instead of guessing.
- **Ambiguity resolution and evidence:** unclear or lookalike terms ("starch", "natural flavors", "dextrin", "malt" versus "maltodextrin" versus "malt vinegar") and the scope of allergen notes get a three-way outcome: safe, unsafe or unknown. Explicit precedence rules decide, unknown is never treated as safe, and every verdict cites the tree nodes and rules that produced it.

It's rule-based, with no machine learning and no LLM. It rates products, not people, and always reminds users to read the label.

## Why it matters

People with celiac disease often struggle to tell whether a product is truly safe. Labels list ingredients but often don't say whether a product is certified gluten-free, and a wrong answer can affect someone's health. A strict gluten-free diet is currently the only treatment, so trustworthy, explainable information matters.

## The hard problem

Parsing real, messy ingredient lists at scale, and resolving ambiguous terms, while staying strict *and* accurate: never marking gluten as safe, and not flagging safe products as risky.

## Success criteria

1. **Parsing:** at least 98% of 100,000 uploaded Open Food Facts ingredient lists (or the largest set the upload limit allows, with the size stated) parse in under 60 seconds.
2. **Analyzer:** every compiled rule set is proven monotone, with zero unresolved conflicts.
3. **Analyzer check:** the analyzer rejects a deliberately non-monotone test rule, such as one where a "gluten-free" word cancels a wheat match.
4. **Mutation tests:** inserting a gluten term at 10,000 random positions, nesting levels and wordings never produces a "safe" verdict.
5. **Reference agreement:** at least 95% agreement with Open Food Facts gluten allergen tags, with 200 disagreements hand-reviewed and categorized.
6. **Accuracy while strict:** at most 5% of 300 hand-labeled, truly gluten-free products are flagged unsafe or unknown.

## Stages

1. Importer for an Open Food Facts subset
2. Grammar and parser
3. Rule language and compiler
4. Analyzer
5. Ambiguity rules and evidence
6. Tests against the reference, mutations and the hand-labeled set
7. Localhost page showing the parsed tree, verdict, evidence and a results report

## Stack

Python for the parser, rule-language compiler, analyzer and matcher; pytest for tests; SQLite for the product subset; and FastAPI or Flask serving a plain HTML and JavaScript page. Runs locally, with no GPU, no ML, no live data and no internet connection.

## Rule sources

Gluten rules are based on guidance from the U.S. FDA gluten-free labeling rule, the Celiac Disease Foundation and Coeliac UK. Each rule records its source.

## Data and disclaimer

Product data comes from [Open Food Facts](https://world.openfoodfacts.org) under the Open Database License (ODbL). Only a subset is used, and the full data files aren't committed to this repository.

This tool doesn't give medical advice. Always read the product label.

## Status

Planning stage. The engine is new code, to be built and tested one stage at a time.

## License

MIT
