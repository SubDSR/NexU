"""Modelo de ingresos: el estudiante no paga comisión; el propietario paga 10% al concretarse."""
from __future__ import annotations
import pytest
from app.services.pricing import booking_amounts
from tests.test_flujos_e2e import API, _register, _publicar


def test_calculo_de_comision():
    assert booking_amounts(520.0, 3) == (156.0, 1560.0)
    assert booking_amounts(333.33, 1) == (33.33, 333.33)


def test_el_servidor_ignora_montos_enviados_por_el_cliente(client):
    host, est = _register(client, "host", "cmh"), _register(client, "tenant", "cme")
    prop = _publicar(client, host)  # precio de la propiedad: lo fija el propietario
    precio = client.get(f"{API}/properties/{prop['id']}").json()["pricePerMonth"]
    b = client.post(f"{API}/bookings", headers=est["h"], json={
        "propertyId": prop["id"], "tenantId": est["id"], "hostId": host["id"], "startMonth": "2027-03",
        "durationMonths": 3, "residentCount": 1,
        "pricePerMonth": 1.0, "serviceFee": 0.0, "totalAmount": 1.0}).json()  # intento de pagar S/ 1
    assert b["pricePerMonth"] == precio
    assert b["totalAmount"] == pytest.approx(precio * 3)         # el estudiante no paga recargo
    assert b["serviceFee"] == pytest.approx(precio * 3 * 0.10)   # comisión a cargo del propietario


def test_reserva_sin_montos_en_el_body(client):
    host, est = _register(client, "host", "cmh2"), _register(client, "tenant", "cme2")
    prop = _publicar(client, host)
    r = client.post(f"{API}/bookings", headers=est["h"], json={
        "propertyId": prop["id"], "tenantId": est["id"], "hostId": host["id"], "startMonth": "2027-03",
        "durationMonths": 1, "residentCount": 1})
    assert r.status_code == 201, r.text


def test_estadisticas_del_propietario_descuentan_la_comision(client):
    host, est = _register(client, "host", "cmh3"), _register(client, "tenant", "cme3")
    prop = _publicar(client, host)
    b = client.post(f"{API}/bookings", headers=est["h"], json={
        "propertyId": prop["id"], "tenantId": est["id"], "hostId": host["id"], "startMonth": "2027-03",
        "durationMonths": 2, "residentCount": 1}).json()
    antes = client.get(f"{API}/host/stats", params={"hostId": host["id"]}, headers=host["h"]).json()
    assert antes["totalRevenue"] == 0 and antes["netRevenue"] == 0  # pendiente: aún no hay ingreso
    client.patch(f"{API}/bookings/{b['id']}/status", headers=host["h"], json={"status": "completed"})
    s = client.get(f"{API}/host/stats", params={"hostId": host["id"]}, headers=host["h"]).json()
    assert s["totalRevenue"] == pytest.approx(b["totalAmount"])
    assert s["totalCommission"] == pytest.approx(b["totalAmount"] * 0.10)
    assert s["netRevenue"] == pytest.approx(b["totalAmount"] * 0.90)
