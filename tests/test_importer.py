from conftest import SAMPLE

from gfshelf import db, importer


def test_imports_sample_and_skips_broken_records(conn):
    report = importer.import_jsonl(conn, SAMPLE)
    assert report.imported == 25
    assert report.skipped_bad_barcode == 1
    assert report.skipped_no_name == 1
    assert db.count(conn) == 25


def test_reimport_does_not_duplicate(conn):
    importer.import_jsonl(conn, SAMPLE)
    importer.import_jsonl(conn, SAMPLE)
    assert db.count(conn) == 25


def test_tags_round_trip(conn):
    importer.import_jsonl(conn, SAMPLE)
    bread = db.search(conn, "Classic White Bread")[0]
    assert bread.allergens_tags == ["en:gluten"]
    assert bread.ingredients_text.startswith("Wheat flour")


def test_comma_separated_tags_are_split():
    product = importer.record_to_product(
        {"code": "4006381333931", "product_name": "X", "allergens_tags": "en:gluten, en:milk"}
    )
    assert product.allergens_tags == ["en:gluten", "en:milk"]
