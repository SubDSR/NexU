from __future__ import annotations

from app.services.district_context import normalizar_distrito

API = "/api/v1"


def test_contexto_de_un_distrito_trae_fuente_y_periodo(client):
    r = client.get(f"{API}/districts/Miraflores/crime-context")
    assert r.status_code == 200
    d = r.json()
    assert d["district"] == "Miraflores"
    assert d["reportedRate"] > 0 and d["reportedCount"] > 0 and d["population"] > 0
    assert d["periodFrom"] < d["periodTo"]
    assert "SIDPOL" in d["source"] and d["populationYear"] >= 2020
    assert d["includedCrimes"]


def test_tilde_y_mayusculas_no_importan(client):
    a = client.get(f"{API}/districts/Jesús María/crime-context").json()
    b = client.get(f"{API}/districts/JESUS MARIA/crime-context").json()
    assert a["reportedCount"] == b["reportedCount"]


def test_distrito_desconocido_da_404(client):
    assert client.get(f"{API}/districts/Atlantida/crime-context").status_code == 404


def test_todos_los_distritos_del_seed_tienen_dato(client):
    for p in client.get(f"{API}/properties/search").json():
        assert client.get(f"{API}/districts/{p['district']}/crime-context").status_code == 200, p["district"]


def test_normalizar_distrito():
    assert normalizar_distrito(" Breña ") == "BRENA"
    assert normalizar_distrito("San  Martín de Porres") == "SAN MARTIN DE PORRES"


def test_cercado_de_lima_es_el_distrito_lima():
    assert normalizar_distrito("Cercado de Lima") == "LIMA"
