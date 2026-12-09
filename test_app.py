import pytest
from app import create_app


@pytest.fixture
def c(tmp_path):
    return create_app(str(tmp_path / "t.db")).test_client()


def mk(c, sku="A1", name="Cable", level=2):
    return c.post("/api/items", json={"sku": sku, "name": name, "reorder_level": level})


def test_health_and_page(c):
    assert c.get("/api/health").json["service"] == "shelflog"
    assert b"ShelfLog" in c.get("/").data


def test_add_item_uppercases_sku(c):
    r = mk(c, sku="a1")
    assert r.status_code == 201 and r.json["sku"] == "A1" and r.json["qty"] == 0


def test_validation(c):
    assert mk(c, sku="").status_code == 400
    assert mk(c, name="").status_code == 400
    assert c.post("/api/items", json={"sku": "B", "name": "n", "reorder_level": -1}).status_code == 400
    assert mk(c).status_code == 201 and mk(c).status_code == 409


def test_movements_change_stock(c):
    mk(c, level=1)
    assert c.post("/api/items/A1/movements", json={"delta": 5}).json["qty"] == 5
    assert c.post("/api/items/A1/movements", json={"delta": -3}).json["qty"] == 2


def test_negative_stock_rejected(c):
    mk(c)
    assert c.post("/api/items/A1/movements", json={"delta": -1}).status_code == 400
    assert c.post("/api/items/A1/movements", json={"delta": 0}).status_code == 400
    assert c.post("/api/items/ZZ/movements", json={"delta": 1}).status_code == 404


def test_low_stock_flag_and_list(c):
    mk(c, sku="A1", level=2)
    mk(c, sku="B2", level=0)
    c.post("/api/items/A1/movements", json={"delta": 1})
    c.post("/api/items/B2/movements", json={"delta": 5})
    d = c.get("/api/items").json
    assert d["low_stock"] == ["A1"] and len(d["items"]) == 2


def test_history_and_delete(c):
    mk(c)
    c.post("/api/items/A1/movements", json={"delta": 4, "note": "delivery"})
    h = c.get("/api/items/A1/movements").json
    assert h[0]["delta"] == 4 and h[0]["note"] == "delivery"
    assert c.delete("/api/items/A1").status_code == 200
    assert c.get("/api/items/A1/movements").status_code == 404
