import pytest

from gfshelf import barcode


@pytest.mark.parametrize(
    "code",
    [
        "036000291452",   # UPC-A example from the GS1 spec
        "4006381333931",  # EAN-13 example
        "0036000291452",  # the UPC-A above as EAN-13
    ],
)
def test_valid_codes(code):
    assert barcode.is_valid(code)


@pytest.mark.parametrize(
    "code",
    [
        "036000291453",   # wrong check digit
        "03600029145",    # too short
        "03600029145a",   # not digits
        "",
    ],
)
def test_invalid_codes(code):
    assert not barcode.is_valid(code)


def test_check_digit_when_total_is_multiple_of_ten():
    # 0 + ... chosen so the weighted sum is a multiple of 10 -> check digit 0
    assert barcode.compute_check_digit("00000000000") == 0


def test_normalize_upc_to_ean():
    assert barcode.normalize("036000291452") == "0036000291452"


def test_normalize_rejects_invalid():
    with pytest.raises(ValueError):
        barcode.normalize("036000291453")
