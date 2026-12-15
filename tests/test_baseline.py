"""Tests for the naive baseline.

Some tests pin down the baseline's KNOWN mistakes on purpose (marked
"known weakness"). When the real engine replaces the baseline, these are the
cases it must get right.
"""

from gfshelf import baseline
from gfshelf.db import Product


def make(ingredients, allergens=None, traces=None, labels=None):
    return Product(
        code="4006381333931",
        product_name="Test",
        ingredients_text=ingredients,
        allergens_tags=allergens or [],
        traces_tags=traces or [],
        labels_tags=labels or [],
    )


def test_wheat_is_unsafe():
    result = baseline.check(make("Wheat flour, water, salt."))
    assert result.verdict == baseline.UNSAFE
    assert "wheat" in result.matched_terms


def test_allergen_tag_alone_is_unsafe():
    result = baseline.check(make("Flour, water.", allergens=["en:gluten"]))
    assert result.verdict == baseline.UNSAFE


def test_may_contain_is_unknown():
    result = baseline.check(make("Corn, oil, salt. May contain traces of nuts."))
    assert result.verdict == baseline.UNKNOWN


def test_empty_ingredients_are_unknown():
    assert baseline.check(make("")).verdict == baseline.UNKNOWN


def test_baseline_never_says_safe():
    result = baseline.check(make("Rice, water, salt."))
    assert result.verdict == baseline.NO_TERMS_FOUND
    assert result.verdict != "safe"


def test_known_weakness_buckwheat_flagged_as_wheat():
    # Buckwheat is not wheat. The real engine must fix this.
    result = baseline.check(make("Buckwheat flour, rice flour, salt."))
    assert result.verdict == baseline.UNSAFE


def test_known_weakness_wheat_free_flagged():
    # "Wheat-free" is not understood. The real engine must fix this.
    result = baseline.check(make("Water, soybeans, salt. Wheat-free."))
    assert result.verdict == baseline.UNSAFE


def test_known_weakness_maltodextrin_flagged_as_malt():
    # Maltodextrin is usually gluten-free; the baseline matches "malt" inside it.
    result = baseline.check(make("Sugar, maltodextrin, citric acid."))
    assert result.verdict == baseline.UNSAFE
