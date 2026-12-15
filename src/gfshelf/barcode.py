"""Barcode validation for UPC-A (12 digits) and EAN-13 (13 digits).

Both use the GS1 mod-10 check digit. A UPC-A code is the same as an EAN-13
code with a leading zero, so we normalize everything to 13 digits.
"""


def compute_check_digit(digits: str) -> int:
    """Return the GS1 check digit for a code given WITHOUT its check digit.

    Working from the rightmost digit, weights alternate 3, 1, 3, 1, ...
    The check digit brings the weighted sum up to the next multiple of 10.
    """
    if not digits.isdigit():
        raise ValueError("barcode must contain only digits")
    total = 0
    for position, char in enumerate(reversed(digits)):
        weight = 3 if position % 2 == 0 else 1
        total += int(char) * weight
    return (10 - total % 10) % 10


def is_valid(code: str) -> bool:
    """True if `code` is a well-formed UPC-A or EAN-13 with a correct check digit.

    A valid check digit only means the number is well formed, not that the
    product exists.
    """
    code = code.strip()
    if not code.isdigit() or len(code) not in (12, 13):
        return False
    return compute_check_digit(code[:-1]) == int(code[-1])


def normalize(code: str) -> str:
    """Return the 13-digit EAN form of a valid UPC-A or EAN-13 code."""
    code = code.strip()
    if not is_valid(code):
        raise ValueError(f"invalid barcode: {code!r}")
    return code.zfill(13)
