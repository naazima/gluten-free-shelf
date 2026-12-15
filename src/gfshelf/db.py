"""SQLite storage for the Open Food Facts product subset."""

import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    code             TEXT PRIMARY KEY,   -- 13-digit EAN
    product_name     TEXT NOT NULL,
    brands           TEXT,
    ingredients_text TEXT,
    allergens_tags   TEXT NOT NULL DEFAULT '[]',  -- JSON list, e.g. ["en:gluten"]
    traces_tags      TEXT NOT NULL DEFAULT '[]',  -- JSON list ("may contain")
    labels_tags      TEXT NOT NULL DEFAULT '[]'   -- JSON list, e.g. ["en:gluten-free"]
);
"""


@dataclass
class Product:
    code: str
    product_name: str
    brands: str = ""
    ingredients_text: str = ""
    allergens_tags: list[str] = field(default_factory=list)
    traces_tags: list[str] = field(default_factory=list)
    labels_tags: list[str] = field(default_factory=list)


def connect(path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def upsert(conn: sqlite3.Connection, product: Product) -> None:
    conn.execute(
        """
        INSERT INTO products (code, product_name, brands, ingredients_text,
                              allergens_tags, traces_tags, labels_tags)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(code) DO UPDATE SET
            product_name = excluded.product_name,
            brands = excluded.brands,
            ingredients_text = excluded.ingredients_text,
            allergens_tags = excluded.allergens_tags,
            traces_tags = excluded.traces_tags,
            labels_tags = excluded.labels_tags
        """,
        (
            product.code,
            product.product_name,
            product.brands,
            product.ingredients_text,
            json.dumps(product.allergens_tags),
            json.dumps(product.traces_tags),
            json.dumps(product.labels_tags),
        ),
    )


def _row_to_product(row: sqlite3.Row) -> Product:
    return Product(
        code=row["code"],
        product_name=row["product_name"],
        brands=row["brands"] or "",
        ingredients_text=row["ingredients_text"] or "",
        allergens_tags=json.loads(row["allergens_tags"]),
        traces_tags=json.loads(row["traces_tags"]),
        labels_tags=json.loads(row["labels_tags"]),
    )


def get(conn: sqlite3.Connection, code: str) -> Product | None:
    row = conn.execute("SELECT * FROM products WHERE code = ?", (code,)).fetchone()
    return _row_to_product(row) if row else None


def search(conn: sqlite3.Connection, query: str, limit: int = 50) -> list[Product]:
    like = f"%{query}%"
    rows = conn.execute(
        """
        SELECT * FROM products
        WHERE code LIKE ? OR product_name LIKE ? OR brands LIKE ?
        ORDER BY product_name
        LIMIT ?
        """,
        (like, like, like, limit),
    ).fetchall()
    return [_row_to_product(r) for r in rows]


def count(conn: sqlite3.Connection) -> int:
    return conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
