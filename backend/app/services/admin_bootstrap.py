"""Alta de la cuenta de administrador a partir de variables de entorno."""
from __future__ import annotations
import logging
from datetime import date
from app.core.security import hash_password
from app.models.user import User
from app.repositories.base import UserRepository

log = logging.getLogger("nexu.admin")


def ensure_admin(users: UserRepository, email: str, password: str) -> str:
    """Crea el administrador si no existe. Devuelve 'created' | 'exists' | 'skipped' | 'conflict'.

    - Idempotente: si ya hay un admin con ese correo, no toca su contraseña.
    - Nunca promueve a un usuario ya registrado: alguien pudo haberse registrado antes con
      ese correo (el registro no verifica el email) y conservaría una contraseña que el operador
      no conoce.
    """
    if not email or not password:
        return "skipped"
    email = email.strip().lower()
    existing = users.get_by_email(email)
    if existing is not None:
        if existing.role == "admin":
            return "exists"
        log.error("ADMIN_EMAIL (%s) ya está registrado con rol '%s'; no se promueve. "
                  "Usa otro correo o elimina esa cuenta.", email, existing.role)
        return "conflict"
    new_id = users.next_id()
    users.create(User(
        id=new_id, email=email, hashed_password=hash_password(password),
        first_name="Administración", last_name="NexU", role="admin",
        avatar_url=f"https://i.pravatar.cc/150?u={new_id}", phone="", bio="",
        created_at=date.today().isoformat(),
    ))
    log.info("Cuenta de administrador creada (%s).", email)
    return "created"
