"""A deliberately naive baseline gluten check.

This is NOT the project's safety engine. It does plain keyword matching on the
raw ingredient text, with no grammar, no parse tree, no rule language and no
analyzer. It exists so the app works end to end today, and so the real engine
(built in later milestones) has a baseline to beat.

Known weaknesses, kept on purpose so the real engine has work to do:
  * "buckwheat" contains the word "wheat" and is wrongly flagged.
  * "wheat-free" or "gluten-free" phrases are not understood.
  * Ambiguous terms ("starch", "natural flavors", "maltodextrin") are not handled.
  * Nested ingredients and allergen-note scope are ignored.

The baseline never returns "safe". If no gluten keyword is found, it returns
"no_terms_found", which only means the keyword list did not match.
"""

import re
from dataclasses import dataclass, field

from .db import Product

# A small starter list of gluten sources. The real rule language will replace it.
GLUTEN_TERMS = ["wheat", "barley", "rye", "malt", "spelt", "seitan", "triticale"]
MAY_CONTAIN_PATTERN = re.compile(r"may contain[^.;]*", re.IGNORECASE)

UNSAFE = "unsafe"
UNKNOWN = "unknown"
NO_TERMS_FOUND = "no_terms_found"


@dataclass
class BaselineVerdict:
    verdict: str
    matched_terms: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)


def check(product: Product) -> BaselineVerdict:
    text = product.ingredients_text.lower()

    if "en:gluten" in product.allergens_tags:
        return BaselineVerdict(UNSAFE, reasons=["Allergen tags list gluten."])

    matched = [t for t in GLUTEN_TERMS if t in text]
    if matched:
        return BaselineVerdict(
            UNSAFE,
            matched_terms=matched,
            reasons=[f"Ingredient text contains: {', '.join(matched)}."],
        )

    may_contain = MAY_CONTAIN_PATTERN.search(text)
    if may_contain or "en:gluten" in product.traces_tags:
        return BaselineVerdict(
            UNKNOWN,
            reasons=["A 'may contain' warning is present."],
        )

    if not text:
        return BaselineVerdict(UNKNOWN, reasons=["No ingredient text available."])

    return BaselineVerdict(
        NO_TERMS_FOUND,
        reasons=["No gluten keyword found. This is not a safety verdict."],
    )
