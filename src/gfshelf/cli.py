"""Command line: import data, search products, run the baseline check.

    python -m gfshelf.cli import data/sample/products.jsonl
    python -m gfshelf.cli search cookies
    python -m gfshelf.cli check 4006381333931
"""

import argparse
import sys

from . import baseline, db, importer

DEFAULT_DB = "gfshelf.sqlite3"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="gfshelf")
    parser.add_argument("--db", default=DEFAULT_DB, help="SQLite database path")
    sub = parser.add_subparsers(dest="command", required=True)

    p_import = sub.add_parser("import", help="import Open Food Facts JSONL")
    p_import.add_argument("path")

    p_search = sub.add_parser("search", help="search by name, brand or barcode")
    p_search.add_argument("query")

    p_check = sub.add_parser("check", help="run the baseline gluten check")
    p_check.add_argument("code")

    args = parser.parse_args(argv)
    conn = db.connect(args.db)

    if args.command == "import":
        report = importer.import_jsonl(conn, args.path)
        print(f"Imported {report.imported} products, skipped {report.skipped}.")
        for err in report.errors:
            print(f"  skipped: {err}")
        return 0

    if args.command == "search":
        for p in db.search(conn, args.query):
            print(f"{p.code}  {p.product_name}  ({p.brands})")
        return 0

    if args.command == "check":
        product = db.get(conn, args.code)
        if product is None:
            print("Product not found.", file=sys.stderr)
            return 1
        result = baseline.check(product)
        print(f"{product.product_name}: {result.verdict}")
        for reason in result.reasons:
            print(f"  - {reason}")
        print("Baseline check only. Always read the product label.")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
