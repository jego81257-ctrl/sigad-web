import pytest
from datetime import date, timedelta


@pytest.mark.asyncio
async def test_create_requerimiento(client, auth_headers):
    payload = {
        "id_req": "REQ-TEST-001",
        "cliente": "Cliente Test",
        "cantidad": 3,
        "modelo": "Dell Latitude 5540",
        "ram_gb": 16,
        "ssd_gb": 512,
        "metodo_clonado": "MDT",
        "fecha_limite": (date.today() + timedelta(days=7)).isoformat(),
    }
    resp = await client.post("/api/requerimientos/", json=payload, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["id_req"] == "REQ-TEST-001"
    assert data["equipos_count"] == 3


@pytest.mark.asyncio
async def test_list_requerimientos(client, auth_headers):
    resp = await client.get("/api/requerimientos/", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_get_equipos_lote(client, auth_headers):
    payload = {
        "id_req": "REQ-LOT-001",
        "cliente": "Cliente Lote",
        "cantidad": 2,
        "modelo": "HP ProBook",
        "ram_gb": 8,
        "ssd_gb": 256,
        "metodo_clonado": "Clonezilla",
        "fecha_limite": (date.today() + timedelta(days=5)).isoformat(),
    }
    await client.post("/api/requerimientos/", json=payload, headers=auth_headers)
    resp = await client.get("/api/lotes/REQ-LOT-001/equipos", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 2
