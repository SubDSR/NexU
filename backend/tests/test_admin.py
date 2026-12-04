"""Cuenta de administrador: alta controlada por entorno y sin vías de escalada."""
from __future__ import annotations
import pytest
from pydantic import ValidationError
from app.config import Settings
from app.core.security import verify_password
from app.repositories.memory import MemoryUserRepository
from app.services.admin_bootstrap import ensure_admin
from tests.test_flujos_e2e import API, _register

PWD = "Contrasena-segura-1"


def _repo():
    return MemoryUserRepository([])


def test_crea_el_admin_y_es_idempotente():
    users = _repo()
    assert ensure_admin(users, "Admin@Nexu.pe", PWD) == "created"
    admin = users.get_by_email("admin@nexu.pe")           # el correo se normaliza
    assert admin.role == "admin" and verify_password(PWD, admin.hashed_password)
    assert ensure_admin(users, "admin@nexu.pe", "otra-contrasena-distinta") == "exists"
    assert verify_password(PWD, users.get_by_email("admin@nexu.pe").hashed_password)  # no la pisa


def test_sin_credenciales_no_crea_nada():
    users = _repo()
    assert ensure_admin(users, "", "") == "skipped" and ensure_admin(users, "a@nexu.pe", "") == "skipped"
    assert users.get_all() == []


def test_nunca_promueve_a_un_usuario_ya_registrado():
    """Si alguien se registró antes con el correo del admin, no hereda el rol."""
    users = _repo()
    from app.models.user import User
    users.create(User(id=1, email="admin@nexu.pe", hashed_password="x", first_name="A", last_name="B",
                      role="tenant", avatar_url="", phone="", bio="", created_at="2026-01-01"))
    assert ensure_admin(users, "admin@nexu.pe", PWD) == "conflict"
    assert users.get_by_email("admin@nexu.pe").role == "tenant"


def test_no_se_puede_registrar_un_admin_por_la_api(client):
    r = client.post(f"{API}/auth/register", json={
        "firstName": "X", "lastName": "Y", "email": "quiere.ser.admin@nexu.pe", "password": "Clave-segura-123", "role": "admin"})
    assert r.status_code == 400


def test_el_perfil_no_permite_cambiar_el_rol(client):
    u = _register(client, "tenant", "esc")
    client.patch(f"{API}/users/{u['id']}/profile", headers=u["h"], json={"role": "admin", "firstName": "X", "lastName": "Y", "phone": "", "bio": ""})
    assert client.get(f"{API}/auth/me", headers=u["h"]).json()["role"] == "tenant"
    assert client.get(f"{API}/admin/verifications", headers=u["h"]).status_code == 403


def test_configuracion_del_admin():
    with pytest.raises(ValidationError, match="juntos"):
        Settings(_env_file=None, debug=True, admin_email="a@nexu.pe")
    with pytest.raises(ValidationError, match="juntos"):
        Settings(_env_file=None, debug=True, admin_password=PWD)
    with pytest.raises(ValidationError, match="ADMIN_PASSWORD"):
        Settings(_env_file=None, debug=True, admin_email="a@nexu.pe", admin_password="corta")
    assert Settings(_env_file=None, debug=True, admin_email="a@nexu.pe", admin_password=PWD).admin_email == "a@nexu.pe"
