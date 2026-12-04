"""Verificación de propietarios: solicitud (DNI + propiedad) y revisión del equipo."""
from __future__ import annotations
import pytest
from app.config import settings
from tests.test_flujos_e2e import API, _register, _publicar

ADMIN_KEY = "clave-de-prueba-de-administracion-123"
ADMIN = {"X-Admin-Key": ADMIN_KEY}


@pytest.fixture(autouse=True)
def _admin_key(monkeypatch):
    monkeypatch.setattr(settings, "admin_api_key", ADMIN_KEY)


def _solicitar(client, host, prop, dni="12345678", **extra):
    return client.post(f"{API}/verifications", headers=host["h"],
                       json={"dni": dni, "propertyId": prop["id"], **extra})


def _verificado(client, p):
    return client.get(f"{API}/properties/{p['id']}").json()["verifiedHost"]


def test_flujo_completo_solicitud_y_aprobacion(client):
    host = _register(client, "host", "vf1")
    prop = _publicar(client, host)
    assert _verificado(client, prop) is False

    r = _solicitar(client, host, prop, evidenceUrl="https://ejemplo.pe/partida.pdf", notes="Partida registral")
    assert r.status_code == 201, r.text
    d = r.json()
    assert d["status"] == "pending" and d["dniMasked"] == "••••5678" and "dni" not in d
    assert client.get(f"{API}/verifications/me", headers=host["h"]).json()[0]["id"] == d["id"]

    # el equipo ve el DNI completo y el contacto del propietario
    pend = client.get(f"{API}/admin/verifications", params={"status": "pending"}, headers=ADMIN).json()
    item = next(x for x in pend if x["id"] == d["id"])
    assert item["dni"] == "12345678" and item["hostEmail"] == host["email"]

    ok = client.patch(f"{API}/admin/verifications/{d['id']}", headers=ADMIN, json={"decision": "approved"})
    assert ok.status_code == 200 and ok.json()["status"] == "approved"
    assert _verificado(client, prop) is True  # el sello se ve en la propiedad
    # notificación al propietario
    notifs = client.get(f"{API}/users/{host['id']}/notifications", headers=host["h"]).json()
    assert any(n["type"] == "verification_approved" for n in notifs)
    # una propiedad publicada después nace con el sello
    nueva = _publicar(client, host)
    assert _verificado(client, nueva) is True
    # ya verificado: no puede volver a solicitar
    assert _solicitar(client, host, prop).status_code == 409


def test_rechazo_exige_motivo_y_permite_reintentar(client):
    host = _register(client, "host", "vf2")
    prop = _publicar(client, host)
    v = _solicitar(client, host, prop).json()
    assert client.patch(f"{API}/admin/verifications/{v['id']}", headers=ADMIN, json={"decision": "rejected"}).status_code == 400
    r = client.patch(f"{API}/admin/verifications/{v['id']}", headers=ADMIN,
                     json={"decision": "rejected", "note": "El DNI no coincide con el titular"})
    assert r.status_code == 200 and r.json()["reviewNote"] == "El DNI no coincide con el titular"
    assert _verificado(client, prop) is False
    mine = client.get(f"{API}/verifications/me", headers=host["h"]).json()[0]
    assert mine["status"] == "rejected" and "titular" in mine["reviewNote"]
    # puede corregir y volver a solicitar
    assert _solicitar(client, host, prop, dni="87654321").status_code == 201


def test_una_solicitud_pendiente_a_la_vez_y_resolucion_unica(client):
    host = _register(client, "host", "vf3")
    prop = _publicar(client, host)
    v = _solicitar(client, host, prop).json()
    assert _solicitar(client, host, prop).status_code == 409
    client.patch(f"{API}/admin/verifications/{v['id']}", headers=ADMIN, json={"decision": "approved"})
    assert client.patch(f"{API}/admin/verifications/{v['id']}", headers=ADMIN, json={"decision": "approved"}).status_code == 409


@pytest.mark.parametrize("dni", ["1234567", "123456789", "abcdefgh", "1234 678", ""])
def test_dni_invalido(client, dni):
    host = _register(client, "host", "vf4")
    assert _solicitar(client, host, _publicar(client, host), dni=dni).status_code == 422


def test_restricciones_de_quien_puede_solicitar(client):
    host, otro, est = _register(client, "host", "vf5"), _register(client, "host", "vf5b"), _register(client, "tenant", "vf5e")
    prop = _publicar(client, host)
    assert _solicitar(client, otro, prop).status_code == 403      # propiedad ajena
    assert _solicitar(client, est, prop).status_code == 403       # estudiante
    assert _solicitar(client, host, {"id": 999999}).status_code == 404
    assert client.post(f"{API}/verifications", json={"dni": "12345678", "propertyId": prop["id"]}).status_code in (401, 403)
    assert _solicitar(client, host, prop, evidenceUrl="javascript:alert(1)").status_code == 422


def test_el_dni_no_se_expone_en_endpoints_publicos(client):
    host = _register(client, "host", "vf6")
    prop = _publicar(client, host)
    _solicitar(client, host, prop, dni="11223344")
    for url in (f"{API}/users/{host['id']}", f"{API}/properties/{prop['id']}", f"{API}/auth/me"):
        assert "11223344" not in client.get(url, headers=host["h"]).text


def test_panel_admin_protegido_por_clave(client, monkeypatch):
    assert client.get(f"{API}/admin/verifications").status_code == 403
    assert client.get(f"{API}/admin/verifications", headers={"X-Admin-Key": "otra-clave"}).status_code == 403
    host = _register(client, "host", "vf7")
    assert client.get(f"{API}/admin/verifications", headers=host["h"]).status_code == 403  # un JWT no basta
    assert client.get(f"{API}/admin/verifications", params={"status": "otro"}, headers=ADMIN).status_code == 400
    # sin clave configurada el panel queda deshabilitado, aunque envíen una
    monkeypatch.setattr(settings, "admin_api_key", "")
    assert client.get(f"{API}/admin/verifications", headers={"X-Admin-Key": ""}).status_code == 403
    assert client.patch(f"{API}/admin/verifications/1", headers={"X-Admin-Key": ""},
                        json={"decision": "approved"}).status_code == 403


def test_clave_de_admin_corta_se_rechaza_al_configurar():
    from pydantic import ValidationError
    from app.config import Settings
    with pytest.raises(ValidationError, match="ADMIN_API_KEY"):
        Settings(_env_file=None, debug=True, admin_api_key="corta")
