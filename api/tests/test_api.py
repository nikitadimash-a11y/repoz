# Автотесты API. Запуск: cd api && python -m pytest tests -v
# Нужна запущенная база PostgreSQL и переменная DATABASE_URL.
import uuid

import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def new_inv():
    # каждый раз новый инвентарный номер, чтобы тесты не мешали друг другу
    return "TEST-" + uuid.uuid4().hex[:8]


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_list_has_start_records(client):
    r = client.get("/equipment")
    assert r.status_code == 200
    assert len(r.json()) >= 3


def test_create_equipment(client):
    inv = new_inv()
    r = client.post("/equipment", json={"name": "Проектор Epson", "inventory_number": inv})
    assert r.status_code == 201
    body = r.json()
    assert body["name"] == "Проектор Epson"
    assert body["inventory_number"] == inv
    assert body["status"] == "available"


def test_create_without_name(client):
    r = client.post("/equipment", json={"inventory_number": new_inv()})
    assert r.status_code == 422


def test_duplicate_inventory_number(client):
    inv = new_inv()
    first = client.post("/equipment", json={"name": "Ноутбук", "inventory_number": inv})
    assert first.status_code == 201
    second = client.post("/equipment", json={"name": "Другой ноутбук", "inventory_number": inv})
    assert second.status_code == 409


def test_wrong_status(client):
    r = client.post("/equipment", json={"name": "Принтер", "inventory_number": new_inv(), "status": "broken"})
    assert r.status_code == 422


def test_change_status(client):
    inv = new_inv()
    item = client.post("/equipment", json={"name": "Принтер Canon", "inventory_number": inv}).json()
    r = client.put(f"/equipment/{item['id']}",
                   json={"name": "Принтер Canon", "inventory_number": inv, "status": "in_repair"})
    assert r.status_code == 200
    assert client.get(f"/equipment/{item['id']}").json()["status"] == "in_repair"


def test_delete(client):
    item = client.post("/equipment", json={"name": "Старый монитор", "inventory_number": new_inv()}).json()
    r = client.delete(f"/equipment/{item['id']}")
    assert r.status_code == 204
    assert client.get(f"/equipment/{item['id']}").status_code == 404
