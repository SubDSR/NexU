"""
Casos de uso de extremo a extremo (a nivel API), válidos en memoria, SQLite y Postgres.

Cubren el recorrido real: crear cuenta -> login -> buscar -> reservar -> el propietario
la ve -> conversación -> notificaciones. También fijan las reglas de
autorización (cada usuario solo accede a lo suyo) y las notificaciones al propietario.
"""
from __future__ import annotations
import time
API = "/api/v1"


def _uniq() -> str:
    return str(int(time.time() * 1000))


def _register(client, role: str, label: str):
    email = f"{label}.{_uniq()}@nexu.pe"
    r = client.post(f"{API}/auth/register", json={
        "firstName": label.capitalize(), "lastName": "Prueba", "email": email,
        "password": "Clave-segura-123", "role": role,
    })
    assert r.status_code == 201, r.text
    d = r.json()
    return {"email": email, "id": d["user"]["id"], "h": {"Authorization": f"Bearer {d['accessToken']}"}, "data": d}


# ── Cuenta ───────────────────────────────────────────────────────────────────

def test_crear_cuenta_estudiante_y_login(client):
    u = _register(client, "tenant", "estudiante")
    assert u["data"]["user"]["role"] == "tenant"
    assert "hashedPassword" not in u["data"]["user"]
    r = client.post(f"{API}/auth/login", json={"email": u["email"], "password": "Clave-segura-123"})
    assert r.status_code == 200
    me = client.get(f"{API}/auth/me", headers={"Authorization": f"Bearer {r.json()['accessToken']}"})
    assert me.json()["email"] == u["email"]


def test_registro_rechaza_email_duplicado_rol_invalido_y_clave_incorrecta(client):
    u = _register(client, "tenant", "dup")
    base = {"firstName": "A", "lastName": "B", "email": u["email"], "password": "x", "role": "tenant"}
    assert client.post(f"{API}/auth/register", json=base).status_code == 409
    assert client.post(f"{API}/auth/register", json={**base, "email": f"o.{_uniq()}@nexu.pe", "role": "admin"}).status_code == 400
    assert client.post(f"{API}/auth/login", json={"email": u["email"], "password": "mala"}).status_code == 401


def test_refresh_token_y_endpoints_protegidos(client):
    u = _register(client, "tenant", "tok")
    assert client.get(f"{API}/bookings?tenantId={u['id']}").status_code in (401, 403)
    rt = u["data"]["refreshToken"]
    r = client.post(f"{API}/auth/refresh", headers={"Authorization": f"Bearer {rt}"})
    assert r.status_code == 200 and r.json()["accessToken"]
    # un refresh token no sirve como access token
    assert client.get(f"{API}/auth/me", headers={"Authorization": f"Bearer {rt}"}).status_code == 401


def test_preferencias_de_convivencia_persisten(client):
    u = _register(client, "tenant", "prefs")
    prefs = {"lifestylePreferences": {"sleepSchedule": "early", "studyHabits": "home", "noiseLevel": "quiet",
             "cleanliness": "high", "guestsPolicy": "few", "smokingPolicy": "no", "petsPolicy": "no",
             "targetUniversity": "PUCP", "maxMonthlyBudget": 700.0}}
    r = client.patch(f"{API}/users/{u['id']}/preferences", headers=u["h"], json=prefs)
    assert r.status_code == 200
    got = client.get(f"{API}/auth/me", headers=u["h"]).json()
    assert got["lifestylePreferences"]["targetUniversity"] == "PUCP"
    assert got["lifestylePreferences"]["maxMonthlyBudget"] == 700.0


# ── Propietario publica, estudiante busca y reserva ──────────────────────────

PROP = {
    "title": "E2E Habitación cerca de UNMSM", "description": "Habitación de prueba e2e luminosa y tranquila.",
    "shortDescription": "Hab e2e", "roomType": "room", "pricePerMonth": 520.0, "location": "Av. Venezuela 100",
    "district": "Cercado de Lima", "lat": -12.056, "lng": -77.084, "capacity": 1, "bedrooms": 1, "beds": 1,
    "bathrooms": 1, "nearestUniversity": "UNMSM", "distanceToUniversityMinutes": 7, "amenities": ["WIFI"],
}


def _publicar(client, host):
    r = client.post(f"{API}/properties", headers=host["h"], json=PROP)
    assert r.status_code == 201, r.text
    return r.json()


def test_flujo_completo_publicar_buscar_reservar_y_propietario_la_ve(client):
    host = _register(client, "host", "anfitrion")
    estudiante = _register(client, "tenant", "alumno")

    prop = _publicar(client, host)
    assert prop["hostId"] == host["id"]

    # buscar: aparece por universidad y por distrito
    res = client.get(f"{API}/properties/search", params={"nearestUniversity": "UNMSM", "district": "Cercado"})
    assert prop["id"] in [p["id"] for p in res.json()]
    assert client.get(f"{API}/properties/{prop['id']}").json()["title"] == PROP["title"]

    # reservar
    price, months = prop["pricePerMonth"], 3
    fee = round(price * months * 0.14, 2)
    r = client.post(f"{API}/bookings", headers=estudiante["h"], json={
        "propertyId": prop["id"], "tenantId": estudiante["id"], "hostId": host["id"],
        "startMonth": "2027-03", "durationMonths": months, "residentCount": 1,
        "pricePerMonth": price, "serviceFee": fee, "totalAmount": price * months + fee,
        "guestMessage": "Hola, me interesa para el ciclo 2027-1",
    })
    assert r.status_code == 201, r.text
    b = r.json()
    assert b["tenantFirstName"] == "Alumno" and b["propertyTitle"] == PROP["title"]
    assert b["status"] == "pending"

    # el estudiante la ve en sus reservas (nace como solicitud pendiente)
    mias = client.get(f"{API}/bookings", params={"tenantId": estudiante["id"]}, headers=estudiante["h"]).json()
    assert [x["id"] for x in mias] == [b["id"]]

    # el propietario la ve en sus reservas, en actividad y en estadísticas
    del_host = client.get(f"{API}/bookings", params={"hostId": host["id"]}, headers=host["h"]).json()
    assert b["id"] in [x["id"] for x in del_host]
    assert b["id"] in [x["id"] for x in client.get(f"{API}/host/activity", params={"hostId": host["id"]}, headers=host["h"]).json()]
    stats = client.get(f"{API}/host/stats", params={"hostId": host["id"]}, headers=host["h"])
    assert stats.status_code == 200

    # el propietario la confirma, el estudiante lo ve reflejado y recibe notificación
    assert client.patch(f"{API}/bookings/{b['id']}/status", headers=host["h"], json={"status": "confirmed"}).status_code == 204
    mias = client.get(f"{API}/bookings", params={"tenantId": estudiante["id"]}, headers=estudiante["h"]).json()
    assert mias[0]["status"] == "confirmed"
    notifs = client.get(f"{API}/users/{estudiante['id']}/notifications", headers=estudiante["h"]).json()
    assert any(n["type"] == "booking_confirmed" for n in notifs)
    assert client.patch(f"{API}/bookings/{b['id']}/status", headers=host["h"], json={"status": "inventado"}).status_code == 400
    assert client.patch(f"{API}/bookings/999999/status", headers=host["h"], json={"status": "cancelled"}).status_code == 404


# ── Notificaciones y mensajería ──────────────────────────────────────────────

def test_reservar_notifica_al_propietario(client):
    host = _register(client, "host", "notif")
    est = _register(client, "tenant", "notifest")
    prop = _publicar(client, host)
    client.post(f"{API}/bookings", headers=est["h"], json={
        "propertyId": prop["id"], "tenantId": est["id"], "hostId": host["id"], "startMonth": "2027-03",
        "durationMonths": 1, "residentCount": 1, "pricePerMonth": 520.0, "serviceFee": 72.8, "totalAmount": 592.8})
    notifs = client.get(f"{API}/users/{host['id']}/notifications", headers=host["h"]).json()
    nb = [n for n in notifs if n["type"] == "new_booking"]
    assert len(nb) == 1 and nb[0]["read"] is False and "Notifest" in nb[0]["message"]


def test_notificaciones_semilla_y_marcar_leida(client, tenant_headers):
    login = client.post(f"{API}/auth/login", json={"email": "ana.garcia@pucp.pe", "password": "password123"}).json()
    uid = login["user"]["id"]
    notifs = client.get(f"{API}/users/{uid}/notifications", headers=tenant_headers).json()
    assert notifs, "la semilla debería traer notificaciones para Ana"
    n = notifs[0]
    assert client.patch(f"{API}/notifications/{n['id']}/read", headers=tenant_headers).status_code == 204
    after = {x["id"]: x for x in client.get(f"{API}/users/{uid}/notifications", headers=tenant_headers).json()}
    assert after[n["id"]]["read"] is True
    assert client.patch(f"{API}/notifications/999999/read", headers=tenant_headers).status_code == 404


def test_estudiante_puede_iniciar_chat_con_propietario(client):
    host = _register(client, "host", "chathost")
    est = _register(client, "tenant", "chatest")
    prop = _publicar(client, host)
    r = client.post(f"{API}/properties/{prop['id']}/contact", headers=est["h"], json={"text": "Hola, ¿sigue disponible?"})
    assert r.status_code == 201, r.text
    conv = r.json()
    assert set(conv["participants"]) == {est["id"], host["id"]} and conv["propertyId"] == prop["id"]
    # el propietario lo ve y responde
    h_convs = client.get(f"{API}/users/{host['id']}/conversations", headers=host["h"]).json()
    assert [m["text"] for c in h_convs if c["id"] == conv["id"] for m in c["messages"]] == ["Hola, ¿sigue disponible?"]
    assert client.post(f"{API}/conversations/{conv['id']}/messages", headers=host["h"],
                       json={"senderId": host["id"], "text": "Sí, sigue disponible"}).status_code == 201
    # un segundo contacto reutiliza la misma conversación
    again = client.post(f"{API}/properties/{prop['id']}/contact", headers=est["h"], json={"text": "Gracias"}).json()
    assert again["id"] == conv["id"] and len(again["messages"]) == 3


def test_contacto_valida_propiedad_mensaje_y_autocontacto(client):
    host = _register(client, "host", "cvh")
    est = _register(client, "tenant", "cve")
    prop = _publicar(client, host)
    assert client.post(f"{API}/properties/999999/contact", headers=est["h"], json={"text": "x"}).status_code == 404
    assert client.post(f"{API}/properties/{prop['id']}/contact", headers=est["h"], json={"text": "   "}).status_code == 400
    assert client.post(f"{API}/properties/{prop['id']}/contact", headers=host["h"], json={"text": "x"}).status_code == 400
    assert client.post(f"{API}/properties/{prop['id']}/contact", json={"text": "x"}).status_code in (401, 403)


def test_dos_usuarios_conversan_via_matching_de_roommates(client):
    """Camino de chat que sí existe: conectar roommates -> intercambiar mensajes."""
    a = _register(client, "tenant", "roomA")
    b = _register(client, "tenant", "roomB")
    r = client.post(f"{API}/matching/roommates/{b['id']}/connect", headers=a["h"])
    assert r.status_code == 201, r.text
    conv = r.json()
    assert set(conv["participants"]) == {a["id"], b["id"]}

    m1 = client.post(f"{API}/conversations/{conv['id']}/messages", headers=a["h"],
                     json={"senderId": a["id"], "text": "Hola, ¿buscas roommate?"})
    assert m1.status_code == 201
    m2 = client.post(f"{API}/conversations/{conv['id']}/messages", headers=b["h"],
                     json={"senderId": b["id"], "text": "¡Sí! ¿Cuál es tu presupuesto?"})
    assert m2.status_code == 201
    for u in (a, b):
        convs = client.get(f"{API}/users/{u['id']}/conversations", headers=u["h"]).json()
        mine = next(c for c in convs if c["id"] == conv["id"])
        assert [m["text"] for m in mine["messages"]][-2:] == ["Hola, ¿buscas roommate?", "¡Sí! ¿Cuál es tu presupuesto?"]
        assert mine["messages"][-1]["id"] > mine["messages"][-2]["id"]
    assert client.post(f"{API}/conversations/999999/messages", headers=a["h"],
                       json={"senderId": a["id"], "text": "x"}).status_code == 404


def test_solicitud_de_conexion_aceptar_crea_conversacion(client):
    a = _register(client, "tenant", "reqA")
    b = _register(client, "tenant", "reqB")
    r = client.post(f"{API}/matching/roommates/{b['id']}/request", headers=a["h"])
    assert r.status_code == 201, r.text
    entrantes = client.get(f"{API}/matching/requests", headers=b["h"]).json()
    assert [x["fromId"] for x in entrantes] == [a["id"]]
    ok = client.post(f"{API}/matching/requests/{entrantes[0]['id']}/accept", headers=b["h"])
    assert ok.status_code == 200
    assert set(ok.json()["participants"]) == {a["id"], b["id"]}


def test_resena_de_propiedad(client):
    r = client.get(f"{API}/properties/1/reviews")
    assert r.status_code == 200 and len(r.json()) >= 1


# ── Autorización: cada usuario solo accede a lo suyo ─────────────────────────

def test_no_se_leen_notificaciones_ajenas(client):
    a = _register(client, "tenant", "idorA")
    b = _register(client, "tenant", "idorB")
    assert client.get(f"{API}/users/{b['id']}/notifications", headers=a["h"]).status_code in (401, 403)


def test_no_se_reserva_a_nombre_de_otro(client):
    host = _register(client, "host", "idorH")
    atacante = _register(client, "tenant", "idorT")
    victima = _register(client, "tenant", "idorV")
    prop = _publicar(client, host)
    r = client.post(f"{API}/bookings", headers=atacante["h"], json={
        "propertyId": prop["id"], "tenantId": victima["id"], "hostId": host["id"], "startMonth": "2027-03",
        "durationMonths": 1, "residentCount": 1, "pricePerMonth": 520.0, "serviceFee": 72.8, "totalAmount": 592.8})
    assert r.status_code in (401, 403)


def test_solo_el_propietario_cambia_estado_de_reserva(client):
    host = _register(client, "host", "stH")
    est = _register(client, "tenant", "stT")
    intruso = _register(client, "tenant", "stI")
    prop = _publicar(client, host)
    b = client.post(f"{API}/bookings", headers=est["h"], json={
        "propertyId": prop["id"], "tenantId": est["id"], "hostId": host["id"], "startMonth": "2027-03",
        "durationMonths": 1, "residentCount": 1, "pricePerMonth": 520.0, "serviceFee": 72.8, "totalAmount": 592.8}).json()
    assert client.patch(f"{API}/bookings/{b['id']}/status", headers=intruso["h"],
                        json={"status": "cancelled"}).status_code in (401, 403)


def test_no_se_escribe_en_conversacion_ajena(client):
    a = _register(client, "tenant", "cvA")
    b = _register(client, "tenant", "cvB")
    intruso = _register(client, "tenant", "cvI")
    conv = client.post(f"{API}/matching/roommates/{b['id']}/connect", headers=a["h"]).json()
    r = client.post(f"{API}/conversations/{conv['id']}/messages", headers=intruso["h"],
                    json={"senderId": a["id"], "text": "suplantación"})
    assert r.status_code in (401, 403)


def test_reserva_valida_propiedad_y_propietario(client):
    host = _register(client, "host", "vh")
    otro = _register(client, "host", "vo")
    est = _register(client, "tenant", "vt")
    prop = _publicar(client, host)
    base = {"startMonth": "2027-03", "durationMonths": 1, "residentCount": 1,
            "pricePerMonth": 520.0, "serviceFee": 72.8, "totalAmount": 592.8}
    assert client.post(f"{API}/bookings", headers=est["h"], json={
        **base, "propertyId": 999999, "tenantId": est["id"], "hostId": host["id"]}).status_code == 404
    assert client.post(f"{API}/bookings", headers=est["h"], json={
        **base, "propertyId": prop["id"], "tenantId": est["id"], "hostId": otro["id"]}).status_code == 400
    assert client.post(f"{API}/bookings", headers=host["h"], json={
        **base, "propertyId": prop["id"], "tenantId": host["id"], "hostId": host["id"]}).status_code == 400


def test_estudiante_solo_puede_cancelar_su_reserva(client):
    host = _register(client, "host", "ch")
    est = _register(client, "tenant", "ct")
    prop = _publicar(client, host)
    b = client.post(f"{API}/bookings", headers=est["h"], json={
        "propertyId": prop["id"], "tenantId": est["id"], "hostId": host["id"], "startMonth": "2027-03",
        "durationMonths": 1, "residentCount": 1, "pricePerMonth": 520.0, "serviceFee": 72.8, "totalAmount": 592.8}).json()
    url = f"{API}/bookings/{b['id']}/status"
    assert client.patch(url, headers=est["h"], json={"status": "confirmed"}).status_code == 403
    assert client.patch(url, headers=est["h"], json={"status": "cancelled"}).status_code == 204


def test_reservas_y_panel_ajenos_dan_403(client):
    a = _register(client, "tenant", "oa")
    b = _register(client, "host", "ob")
    assert client.get(f"{API}/bookings", params={"tenantId": b["id"]}, headers=a["h"]).status_code == 403
    assert client.get(f"{API}/bookings", params={"hostId": b["id"]}, headers=a["h"]).status_code == 403
    assert client.get(f"{API}/host/stats", params={"hostId": b["id"]}, headers=a["h"]).status_code == 403


def test_no_se_edita_ni_marca_leido_lo_ajeno(client):
    a = _register(client, "tenant", "ea")
    b = _register(client, "tenant", "eb")
    assert client.patch(f"{API}/users/{b['id']}/profile", headers=a["h"],
                        json={"firstName": "X", "lastName": "Y", "phone": "1", "bio": "b"}).status_code == 403
    assert client.get(f"{API}/users/{b['id']}/conversations", headers=a["h"]).status_code == 403
    # notificación de Carlos (semilla) no la puede marcar un usuario cualquiera
    carlos = client.post(f"{API}/auth/login", json={"email": "carlos.mendoza@gmail.com", "password": "password123"}).json()
    hc = {"Authorization": f"Bearer {carlos['accessToken']}"}
    nid = client.get(f"{API}/users/{carlos['user']['id']}/notifications", headers=hc).json()[0]["id"]
    assert client.patch(f"{API}/notifications/{nid}/read", headers=a["h"]).status_code == 404


# ── Privacidad: perfil público y chat protegido (RF05) ───────────────────────

def test_perfil_publico_no_expone_contacto_ni_secretos(client):
    host = _register(client, "host", "pubh")
    r = client.get(f"{API}/users/{host['id']}")  # sin token: es público
    assert r.status_code == 200
    d = r.json()
    assert d["firstName"] == "Pubh" and "avatarUrl" in d and "bio" in d
    for campo in ("email", "phone", "hashedPassword", "lifestylePreferences"):
        assert campo not in d, f"el perfil público no debe incluir {campo}"
    # el propio usuario sí conserva sus datos completos
    me = client.get(f"{API}/auth/me", headers=host["h"]).json()
    assert me["email"] == host["email"] and "phone" in me


def test_chat_oculta_contactos_hasta_confirmar_reserva(client):
    host = _register(client, "host", "chh")
    est = _register(client, "tenant", "che")
    prop = _publicar(client, host)
    texto = "Mi cel es 987 654 321, escríbeme a ana@gmail.com o https://wa.me/51987654321. Cuarto de S/ 520 desde 2027-03-01"
    conv = client.post(f"{API}/properties/{prop['id']}/contact", headers=est["h"], json={"text": texto})
    assert conv.status_code == 201, conv.text
    conv = conv.json()
    assert conv["contactProtected"] is True
    msg = conv["messages"][-1]["text"]
    for secreto in ("987", "ana@gmail.com", "wa.me"):
        assert secreto not in msg
    assert "S/ 520" in msg and "2027-03-01" in msg  # precios y fechas no se tocan

    # el propietario tampoco ve los contactos mientras no haya reserva confirmada
    hv = client.get(f"{API}/users/{host['id']}/conversations", headers=host["h"]).json()
    assert "987" not in hv[0]["messages"][-1]["text"] and hv[0]["contactProtected"] is True
    # y tampoco al responder: la respuesta del POST ya viene enmascarada
    r = client.post(f"{API}/conversations/{conv['id']}/messages", headers=host["h"],
                    json={"senderId": host["id"], "text": "llámame al 912345678"})
    assert "912345678" not in r.json()["text"]

    # reserva pendiente: sigue oculto
    b = client.post(f"{API}/bookings", headers=est["h"], json={
        "propertyId": prop["id"], "tenantId": est["id"], "hostId": host["id"], "startMonth": "2027-03",
        "durationMonths": 1, "residentCount": 1, "pricePerMonth": 520.0, "serviceFee": 72.8, "totalAmount": 592.8}).json()
    still = client.get(f"{API}/users/{est['id']}/conversations", headers=est["h"]).json()[0]
    assert still["contactProtected"] is True and "987" not in still["messages"][0]["text"]

    # al confirmar el propietario, se revelan los contactos originales
    assert client.patch(f"{API}/bookings/{b['id']}/status", headers=host["h"], json={"status": "confirmed"}).status_code == 204
    open_ = client.get(f"{API}/users/{est['id']}/conversations", headers=est["h"]).json()[0]
    assert open_["contactProtected"] is False
    assert "987 654 321" in open_["messages"][0]["text"] and "ana@gmail.com" in open_["messages"][0]["text"]


def test_chat_de_roommates_no_se_enmascara(client):
    a = _register(client, "tenant", "rma")
    b = _register(client, "tenant", "rmb")
    conv = client.post(f"{API}/matching/roommates/{b['id']}/connect", headers=a["h"]).json()
    r = client.post(f"{API}/conversations/{conv['id']}/messages", headers=a["h"],
                    json={"senderId": a["id"], "text": "mi cel 987654321"})
    assert r.json()["text"] == "mi cel 987654321"  # no hay alquiler en juego: no se oculta
    assert client.get(f"{API}/users/{a['id']}/conversations", headers=a["h"]).json()[0]["contactProtected"] is False


def test_correo_del_estudiante_oculto_al_propietario_hasta_confirmar(client):
    host = _register(client, "host", "emh")
    est = _register(client, "tenant", "eme")
    prop = _publicar(client, host)
    b = client.post(f"{API}/bookings", headers=est["h"], json={
        "propertyId": prop["id"], "tenantId": est["id"], "hostId": host["id"], "startMonth": "2027-03",
        "durationMonths": 1, "residentCount": 1, "pricePerMonth": 520.0, "serviceFee": 72.8, "totalAmount": 592.8}).json()
    assert b["tenantEmail"] is None
    pend = client.get(f"{API}/bookings", params={"hostId": host["id"]}, headers=host["h"]).json()[0]
    assert pend["tenantEmail"] is None and pend["tenantFirstName"] == "Eme"
    act = client.get(f"{API}/host/activity", params={"hostId": host["id"]}, headers=host["h"]).json()[0]
    assert act["tenantEmail"] is None
    client.patch(f"{API}/bookings/{b['id']}/status", headers=host["h"], json={"status": "confirmed"})
    conf = client.get(f"{API}/bookings", params={"hostId": host["id"]}, headers=host["h"]).json()[0]
    assert conf["tenantEmail"] == est["email"]
