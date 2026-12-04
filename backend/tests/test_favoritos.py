"""Favoritos ligados a la cuenta del usuario."""
from __future__ import annotations
from tests.test_flujos_e2e import API, _register, _publicar


def test_favoritos_requieren_sesion(client):
    assert client.get(f"{API}/favorites").status_code in (401, 403)
    assert client.put(f"{API}/favorites/1").status_code in (401, 403)


def test_agregar_listar_y_quitar(client):
    host, est = _register(client, "host", "fvh"), _register(client, "tenant", "fve")
    p1, p2 = _publicar(client, host), _publicar(client, host)
    assert client.get(f"{API}/favorites", headers=est["h"]).json() == []
    assert client.put(f"{API}/favorites/{p1['id']}", headers=est["h"]).status_code == 204
    assert client.put(f"{API}/favorites/{p2['id']}", headers=est["h"]).status_code == 204
    assert client.get(f"{API}/favorites", headers=est["h"]).json() == [p1["id"], p2["id"]]
    assert client.delete(f"{API}/favorites/{p1['id']}", headers=est["h"]).status_code == 204
    assert client.get(f"{API}/favorites", headers=est["h"]).json() == [p2["id"]]


def test_agregar_es_idempotente_y_quitar_inexistente_no_falla(client):
    host, est = _register(client, "host", "fvh2"), _register(client, "tenant", "fve2")
    p = _publicar(client, host)
    for _ in range(2):
        assert client.put(f"{API}/favorites/{p['id']}", headers=est["h"]).status_code == 204
    assert client.get(f"{API}/favorites", headers=est["h"]).json() == [p["id"]]
    assert client.delete(f"{API}/favorites/999999", headers=est["h"]).status_code == 204


def test_propiedad_inexistente_da_404(client):
    est = _register(client, "tenant", "fve3")
    assert client.put(f"{API}/favorites/999999", headers=est["h"]).status_code == 404


def test_cada_usuario_ve_solo_sus_favoritos(client):
    host = _register(client, "host", "fvh4")
    a, b = _register(client, "tenant", "fva"), _register(client, "tenant", "fvb")
    p = _publicar(client, host)
    client.put(f"{API}/favorites/{p['id']}", headers=a["h"])
    assert client.get(f"{API}/favorites", headers=b["h"]).json() == []
