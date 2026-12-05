"""Tests para el flujo de reporte de anuncios."""
from __future__ import annotations
import pytest
from app.main import app
from app.services.admin_bootstrap import ensure_admin
from tests.test_flujos_e2e import API, _register, _publicar

ADMIN_EMAIL = "admin.pruebas@nexu.pe"
ADMIN_PASSWORD = "Admin-de-pruebas-123"


@pytest.fixture(scope="module")
def admin_headers(client):
    ensure_admin(app.state.user_repo, ADMIN_EMAIL, ADMIN_PASSWORD)
    r = client.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['accessToken']}"}


def test_create_report_success(client, admin_headers):
    host = _register(client, "host", "rep1")
    tenant = _register(client, "tenant", "rep1")
    prop = _publicar(client, host)

    r = client.post(
        f"{API}/properties/{prop['id']}/report",
        headers=tenant["h"],
        json={"reason": "Fotos falsas", "details": "Las imágenes no corresponden al inmueble"},
    )
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["propertyId"] == prop["id"]
    assert data["reporterId"] == tenant["id"]
    assert data["reason"] == "Fotos falsas"
    assert data["details"] == "Las imágenes no corresponden al inmueble"
    assert data["status"] == "open"
    assert data["createdAt"]

    # Admin puede ver el reporte
    admin_res = client.get(f"{API}/admin/reports", headers=admin_headers)
    assert admin_res.status_code == 200, admin_res.text
    reports = admin_res.json()
    assert any(rep["id"] == data["id"] and rep["propertyId"] == prop["id"] for rep in reports)


def test_report_requires_auth_401(client):
    r = client.post(
        f"{API}/properties/1/report",
        json={"reason": "Contenido engañoso"},
    )
    assert r.status_code == 401


def test_report_nonexistent_property_404(client, tenant_headers):
    r = client.post(
        f"{API}/properties/999999/report",
        headers=tenant_headers,
        json={"reason": "Propiedad fantasma"},
    )
    assert r.status_code == 404


def test_report_own_property_400(client):
    host = _register(client, "host", "rep_own")
    prop = _publicar(client, host)

    r = client.post(
        f"{API}/properties/{prop['id']}/report",
        headers=host["h"],
        json={"reason": "Auto reporte"},
    )
    assert r.status_code == 400


def test_report_duplicate_409(client):
    host = _register(client, "host", "rep_dup_h")
    tenant = _register(client, "tenant", "rep_dup_t")
    prop = _publicar(client, host)

    r1 = client.post(
        f"{API}/properties/{prop['id']}/report",
        headers=tenant["h"],
        json={"reason": "Precio engañoso"},
    )
    assert r1.status_code == 201

    r2 = client.post(
        f"{API}/properties/{prop['id']}/report",
        headers=tenant["h"],
        json={"reason": "Precio engañoso otra vez"},
    )
    assert r2.status_code == 409


def test_admin_reports_forbidden_for_non_admin(client, tenant_headers, host_headers, admin_headers):
    assert client.get(f"{API}/admin/reports").status_code == 401
    assert client.get(f"{API}/admin/reports", headers=tenant_headers).status_code == 403
    assert client.get(f"{API}/admin/reports", headers=host_headers).status_code == 403
    assert client.get(f"{API}/admin/reports", headers=admin_headers).status_code == 200
