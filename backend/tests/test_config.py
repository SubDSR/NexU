"""La SECRET_KEY firma los JWT: no se permite una clave débil fuera de desarrollo."""
from __future__ import annotations
import pytest
from pydantic import ValidationError
from app.config import Settings, INSECURE_SECRET_KEYS

STRONG = "a" * 64


def _make(**kw):
    return Settings(_env_file=None, **kw)


def test_produccion_rechaza_la_clave_por_defecto():
    with pytest.raises(ValidationError, match="SECRET_KEY"):
        _make(debug=False)


@pytest.mark.parametrize("clave", sorted(INSECURE_SECRET_KEYS) + ["", "   ", "corta-pero-propia"])
def test_produccion_rechaza_claves_de_ejemplo_vacias_o_cortas(clave):
    with pytest.raises(ValidationError, match="SECRET_KEY"):
        _make(debug=False, secret_key=clave)


def test_produccion_acepta_una_clave_propia_y_larga():
    assert _make(debug=False, secret_key=STRONG).secret_key == STRONG


def test_debug_tolera_la_clave_de_ejemplo_pero_avisa(caplog):
    with caplog.at_level("WARNING", logger="nexu.config"):
        s = _make(debug=True)
    assert s.debug is True
    assert "SECRET_KEY insegura" in caplog.text


def test_debug_con_clave_fuerte_no_avisa(caplog):
    with caplog.at_level("WARNING", logger="nexu.config"):
        _make(debug=True, secret_key=STRONG)
    assert "SECRET_KEY" not in caplog.text


def test_debug_es_falso_por_defecto(monkeypatch):
    monkeypatch.delenv("DEBUG", raising=False)
    assert _make(secret_key=STRONG).debug is False


def test_un_token_forjado_con_la_clave_publica_del_repo_es_rechazado(client, monkeypatch):
    """Regresión: con una clave propia, el token firmado con la clave de ejemplo no autentica."""
    from jose import jwt
    from app.config import settings
    monkeypatch.setattr(settings, "secret_key", STRONG)
    forged = jwt.encode({"sub": "1", "type": "access"}, "dev-insecure-secret-change-in-production", algorithm="HS256")
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {forged}"}).status_code == 401
    valid = jwt.encode({"sub": "1", "type": "access", "exp": 9999999999}, STRONG, algorithm="HS256")
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {valid}"}).status_code == 200
