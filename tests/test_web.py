from web.app import create_app


def test_index_lists_products(loaded_db_path):
    client = create_app(str(loaded_db_path)).test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"25 products in the database" in response.data


def test_search(loaded_db_path):
    client = create_app(str(loaded_db_path)).test_client()
    response = client.get("/?q=soy+sauce")
    assert b"Soy Sauce" in response.data
    assert b"Classic White Bread" not in response.data


def test_product_page_shows_baseline_verdict(loaded_db_path):
    client = create_app(str(loaded_db_path)).test_client()
    index = client.get("/?q=Classic+White+Bread").data.decode()
    code = index.split("/product/")[1].split('"')[0]
    page = client.get(f"/product/{code}")
    assert page.status_code == 200
    assert b"unsafe" in page.data
    assert b"Always read the product label" in page.data


def test_unknown_product_is_404(loaded_db_path):
    client = create_app(str(loaded_db_path)).test_client()
    assert client.get("/product/0000000000000").status_code == 404
