"""Crear reseñas: solo reservas completadas del propio estudiante, una por reserva."""
from __future__ import annotations
from tests.test_flujos_e2e import API, _register, _publicar


def _reserva(client, host, est, prop, status=None):
    b = client.post(f"{API}/bookings", headers=est["h"], json={
        "propertyId": prop["id"], "tenantId": est["id"], "hostId": host["id"], "startMonth": "2027-03",
        "durationMonths": 1, "residentCount": 1, "pricePerMonth": 520.0, "serviceFee": 0, "totalAmount": 520.0}).json()
    if status:
        assert client.patch(f"{API}/bookings/{b['id']}/status", headers=host["h"], json={"status": status}).status_code == 204
    return b


def _setup(client, tag, status="completed"):
    host, est = _register(client, "host", f"{tag}h"), _register(client, "tenant", f"{tag}e")
    prop = _publicar(client, host)
    return host, est, prop, _reserva(client, host, est, prop, status)


def test_resena_de_reserva_completada_aparece_y_notifica(client):
    host, est, prop, b = _setup(client, "rv")
    r = client.post(f"{API}/properties/{prop['id']}/reviews", headers=est["h"],
                    json={"bookingId": b["id"], "rating": 5, "comment": " Excelente cuarto, muy tranquilo "})
    assert r.status_code == 201, r.text
    d = r.json()
    assert d["rating"] == 5 and d["comment"] == "Excelente cuarto, muy tranquilo" and d["reviewerFirstName"] == "Rve"
    lista = client.get(f"{API}/properties/{prop['id']}/reviews").json()
    assert [x["id"] for x in lista] == [d["id"]]
    p = client.get(f"{API}/properties/{prop['id']}").json()
    assert p["reviewsCount"] == 1 and p["rating"] == 5
    notifs = client.get(f"{API}/users/{host['id']}/notifications", headers=host["h"]).json()
    assert any(n["type"] == "new_review" for n in notifs)


def test_una_sola_resena_por_reserva(client):
    host, est, prop, b = _setup(client, "rd")
    body = {"bookingId": b["id"], "rating": 4, "comment": "Bien"}
    assert client.post(f"{API}/properties/{prop['id']}/reviews", headers=est["h"], json=body).status_code == 201
    assert client.post(f"{API}/properties/{prop['id']}/reviews", headers=est["h"], json=body).status_code == 409


def test_no_se_resena_reserva_no_completada(client):
    for estado in (None, "confirmed", "cancelled"):
        host, est, prop, b = _setup(client, "rn", status=estado)
        r = client.post(f"{API}/properties/{prop['id']}/reviews", headers=est["h"],
                        json={"bookingId": b["id"], "rating": 3, "comment": "x"})
        assert r.status_code == 400, (estado, r.text)


def test_solo_el_estudiante_de_la_reserva_puede_resenar(client):
    host, est, prop, b = _setup(client, "ra")
    otro = _register(client, "tenant", "raotro")
    body = {"bookingId": b["id"], "rating": 1, "comment": "malo"}
    assert client.post(f"{API}/properties/{prop['id']}/reviews", headers=otro["h"], json=body).status_code == 403
    assert client.post(f"{API}/properties/{prop['id']}/reviews", headers=host["h"], json=body).status_code == 403
    assert client.post(f"{API}/properties/{prop['id']}/reviews", json=body).status_code in (401, 403)


def test_validaciones_de_resena(client):
    host, est, prop, b = _setup(client, "rx")
    url = f"{API}/properties/{prop['id']}/reviews"
    for rating in (0, 6):
        assert client.post(url, headers=est["h"], json={"bookingId": b["id"], "rating": rating, "comment": "x"}).status_code == 422
    assert client.post(url, headers=est["h"], json={"bookingId": b["id"], "rating": 3, "comment": ""}).status_code == 422
    assert client.post(url, headers=est["h"], json={"bookingId": 999999, "rating": 3, "comment": "x"}).status_code == 404
    assert client.post(f"{API}/properties/999999/reviews", headers=est["h"],
                       json={"bookingId": b["id"], "rating": 3, "comment": "x"}).status_code == 404
    # reserva de otra propiedad
    otra = _publicar(client, host)
    assert client.post(f"{API}/properties/{otra['id']}/reviews", headers=est["h"],
                       json={"bookingId": b["id"], "rating": 3, "comment": "x"}).status_code == 404
