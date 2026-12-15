"""A minimal local web page: search products and see the baseline check.

Run from the repo root:
    python -m gfshelf.cli import data/sample/products.jsonl
    flask --app web.app run
then open http://127.0.0.1:5000
"""

import os
import sys
from pathlib import Path

from flask import Flask, abort, g, render_template, request

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from gfshelf import baseline, db  # noqa: E402


def create_app(db_path: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.environ.get(
        "GFSHELF_DB", str(ROOT / "gfshelf.sqlite3")
    )

    def get_conn():
        if "conn" not in g:
            g.conn = db.connect(app.config["DB_PATH"])
        return g.conn

    @app.teardown_appcontext
    def close_conn(_exc):
        conn = g.pop("conn", None)
        if conn is not None:
            conn.close()

    @app.route("/")
    def index():
        query = request.args.get("q", "").strip()
        conn = get_conn()
        products = db.search(conn, query) if query else db.search(conn, "", limit=100)
        return render_template(
            "index.html", products=products, query=query, total=db.count(conn)
        )

    @app.route("/product/<code>")
    def product(code: str):
        item = db.get(get_conn(), code)
        if item is None:
            abort(404)
        return render_template("product.html", p=item, result=baseline.check(item))

    return app


app = create_app()
