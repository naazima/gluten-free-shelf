"""Import Open Food Facts products into SQLite.

Accepts JSON Lines in the Open Food Facts product format (one product object
per line, as in their JSONL export). Records with an invalid barcode or no
product name are skipped and counted, never guessed at.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import barcode, db


@dataclass
class ImportReport:
    imported: int = 0
    skipped_bad_barcode: int = 0
    skipped_no_name: int = 0
    skipped_bad_json: int = 0
    errors: list[str] = field(default_factory=list)

    @property
    def skipped(self) -> int:
        return self.skipped_bad_barcode + self.skipped_no_name + self.skipped_bad_json


def _as_list(value) -> list[str]:
    if isinstance(value, list):
        return [str(v) for v in value]
    if isinstance(value, str) and value:
        return [v.strip() for v in value.split(",") if v.strip()]
    return []


def record_to_product(record: dict) -> db.Product:
    """Convert one Open Food Facts record to a Product. Raises ValueError if unusable."""
    raw_code = str(record.get("code", "")).strip()
    if not barcode.is_valid(raw_code):
        raise ValueError(f"bad barcode: {raw_code!r}")
    name = (record.get("product_name") or record.get("product_name_en") or "").strip()
    if not name:
        raise LookupError(f"no product name for {raw_code}")
    return db.Product(
        code=barcode.normalize(raw_code),
        product_name=name,
        brands=(record.get("brands") or "").strip(),
        ingredients_text=(
            record.get("ingredients_text") or record.get("ingredients_text_en") or ""
        ).strip(),
        allergens_tags=_as_list(record.get("allergens_tags")),
        traces_tags=_as_list(record.get("traces_tags")),
        labels_tags=_as_list(record.get("labels_tags")),
    )


def import_jsonl(conn, path: str | Path) -> ImportReport:
    report = ImportReport()
    with open(path, encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                report.skipped_bad_json += 1
                report.errors.append(f"line {line_no}: invalid JSON")
                continue
            try:
                product = record_to_product(record)
            except ValueError as exc:
                report.skipped_bad_barcode += 1
                report.errors.append(f"line {line_no}: {exc}")
                continue
            except LookupError as exc:
                report.skipped_no_name += 1
                report.errors.append(f"line {line_no}: {exc}")
                continue
            db.upsert(conn, product)
            report.imported += 1
    conn.commit()
    return report
