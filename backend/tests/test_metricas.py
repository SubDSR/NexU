"""Métricas del piloto (RF07): cuartos verificados y conversión de chats a reservas cerradas."""
from __future__ import annotations
import pytest
from tests.test_flujos_e2e import API, _register, _publicar


def _metrics(client, h):
    r = client.get(f"{API}/metrics/pilot", headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def test_metricas_requieren_sesion(client):
    assert client.get(f"{API}/metrics/pilot").status_code in (401, 403)


def test_forma_y_rangos(client):
    u = _register(client, "tenant", "mt0")
    m = _metrics(client, u["h"])
    for k in ("activeRooms", "verifiedRooms", "verifiedRate", "chatsStarted", "chatsConverted",
              "conversionRate", "closedBookings", "commissionEarned"):
        assert k in m
    assert 0 <= m["verifiedRate"] <= 1 and 0 <= m["conversionRate"] <= 1
    assert m["verifiedRooms"] <= m["activeRooms"] and m["chatsConverted"] <= m["chatsStarted"]


def test_la_conversion_sube_al_cerrar_una_reserva_tras_un_chat(client):
    host, est = _register(client, "host", "mth"), _register(client, "tenant", "mte")
    antes = _metrics(client, est["h"])
    prop = _publicar(client, host)
    client.post(f"{API}/properties/{prop['id']}/contact", headers=est["h"], json={"text": "¿Sigue libre?"})
    # repetir el contacto no cuenta como otro chat iniciado
    client.post(f"{API}/properties/{prop['id']}/contact", headers=est["h"], json={"text": "Hola de nuevo"})
    medio = _metrics(client, est["h"])
    assert medio["chatsStarted"] == antes["chatsStarted"] + 1
    assert medio["chatsConverted"] == antes["chatsConverted"]
    assert medio["activeRooms"] == antes["activeRooms"] + 1

    b = client.post(f"{API}/bookings", headers=est["h"], json={
        "propertyId": prop["id"], "tenantId": est["id"], "hostId": host["id"], "startMonth": "2027-03",
        "durationMonths": 2, "residentCount": 1}).json()
    pend = _metrics(client, est["h"])
    assert pend["chatsConverted"] == medio["chatsConverted"]          # pendiente: aún no cuenta
    client.patch(f"{API}/bookings/{b['id']}/status", headers=host["h"], json={"status": "completed"})
    fin = _metrics(client, est["h"])
    assert fin["chatsConverted"] == medio["chatsConverted"] + 1
    assert fin["closedBookings"] == medio["closedBookings"] + 1
    assert fin["commissionEarned"] == pytest.approx(medio["commissionEarned"] + b["serviceFee"])


def test_chat_de_roommates_no_cuenta_para_la_conversion(client):
    a, b = _register(client, "tenant", "mra"), _register(client, "tenant", "mrb")
    antes = _metrics(client, a["h"])
    client.post(f"{API}/matching/roommates/{b['id']}/connect", headers=a["h"])
    assert _metrics(client, a["h"])["chatsStarted"] == antes["chatsStarted"]
