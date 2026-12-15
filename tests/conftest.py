import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from gfshelf import db, importer  # noqa: E402

SAMPLE = ROOT / "data" / "sample" / "products.jsonl"


@pytest.fixture
def conn(tmp_path):
    connection = db.connect(tmp_path / "test.sqlite3")
    yield connection
    connection.close()


@pytest.fixture
def loaded_db_path(tmp_path):
    path = tmp_path / "loaded.sqlite3"
    connection = db.connect(path)
    importer.import_jsonl(connection, SAMPLE)
    connection.close()
    return path
