"""Filtros de búsqueda por cercanía al campus y por medidas de seguridad."""
from __future__ import annotations
import copy
from tests.test_flujos_e2e import API, PROP, _register

SEC = {"SECURITY_24H", "CCTV", "SECURE_ENTRANCE"}


def _search(client, **params):
    r = client.get(f"{API}/properties/search", params=params)
    assert r.status_code == 200, r.text
    return r.json()


def _publicar(client, host, minutos, amenidades):
    body = copy.deepcopy(PROP)
    body["distanceToUniversityMinutes"] = minutos
    body["amenities"] = amenidades
    r = client.post(f"{API}/properties", headers=host["h"], json=body)
    assert r.status_code == 201, r.text
    return r.json()


def test_filtro_de_distancia_incluye_el_limite_y_excluye_lo_mas_lejos(client):
    host = _register(client, "host", "dst")
    cerca, justo, lejos = (_publicar(client, host, m, ["WIFI"]) for m in (5, 20, 45))
    ids = {p["id"] for p in _search(client, maxDistanceMinutes=20)}
    assert cerca["id"] in ids and justo["id"] in ids and lejos["id"] not in ids
    assert all(p["distanceToUniversityMinutes"] <= 20 for p in _search(client, maxDistanceMinutes=20))
    assert lejos["id"] in {p["id"] for p in _search(client)}          # sin filtro, aparece


def test_filtro_de_seguridad_exige_alguna_medida(client):
    host = _register(client, "host", "sgr")
    sin = _publicar(client, host, 10, ["WIFI", "SMOKE_DETECTOR"])      # detector de humo no cuenta
    con = {a: _publicar(client, host, 10, ["WIFI", a]) for a in SEC}
    ids = {p["id"] for p in _search(client, hasSecurity="true")}
    assert sin["id"] not in ids
    assert all(p["id"] in ids for p in con.values())
    assert all(SEC & set(p["amenities"]) for p in _search(client, hasSecurity="true"))
    assert sin["id"] in {p["id"] for p in _search(client)}
    assert sin["id"] in {p["id"] for p in _search(client, hasSecurity="false")}   # false = sin filtrar


def test_los_filtros_se_combinan(client):
    host = _register(client, "host", "cmb")
    ok = _publicar(client, host, 10, ["CCTV"])
    lejos_seguro = _publicar(client, host, 50, ["CCTV"])
    cerca_sin = _publicar(client, host, 10, ["WIFI"])
    ids = {p["id"] for p in _search(client, maxDistanceMinutes=15, hasSecurity="true")}
    assert ok["id"] in ids and lejos_seguro["id"] not in ids and cerca_sin["id"] not in ids


def test_distancia_invalida(client):
    assert client.get(f"{API}/properties/search", params={"maxDistanceMinutes": 0}).status_code == 422
    assert client.get(f"{API}/properties/search", params={"maxDistanceMinutes": "x"}).status_code == 422


def test_catalogo_incluye_las_medidas_de_seguridad(client):
    ids = {a["id"] for c in client.get(f"{API}/amenities").json() for a in c["amenities"]}
    assert SEC <= ids


def test_sync_del_catalogo_agrega_lo_que_falta_sin_duplicar():
    """Una BD sembrada antes de añadir las amenidades las recibe al arrancar."""
    from sqlalchemy import create_engine, delete, func, select
    from sqlalchemy.pool import StaticPool
    from app.db import init_db, seed_if_empty, sync_amenity_catalog
    from app.db import tables as t
    eng = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    init_db(eng); seed_if_empty(eng)
    with eng.begin() as c:                                   # simula un catálogo antiguo
        c.execute(delete(t.amenities).where(t.amenities.c.id.in_(SEC)))
    assert sync_amenity_catalog(eng) == 3
    assert sync_amenity_catalog(eng) == 0                    # idempotente
    with eng.connect() as c:
        assert c.scalar(select(func.count()).select_from(t.amenities).where(t.amenities.c.id.in_(SEC))) == 3


def test_amenidades_aceptan_parametro_repetido_y_lista_con_comas(client):
    host = _register(client, "host", "amn")
    p = _publicar(client, host, 10, ["WIFI", "KITCHEN", "CCTV"])
    solo_wifi = _publicar(client, host, 10, ["WIFI"])
    repetido = {x["id"] for x in client.get(f"{API}/properties/search?amenities=WIFI&amenities=KITCHEN").json()}
    con_coma = {x["id"] for x in client.get(f"{API}/properties/search?amenities=WIFI,KITCHEN").json()}
    assert p["id"] in repetido and solo_wifi["id"] not in repetido
    assert con_coma == repetido
    assert client.get(f"{API}/properties/search?amenities=,").status_code == 200   # vacío = sin filtro
