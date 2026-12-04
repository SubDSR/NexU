"""Filtro de contactos del chat protegido (RF05)."""
import pytest
from app.services.contact_guard import mask_contact, PHONE_PLACEHOLDER, EMAIL_PLACEHOLDER, LINK_PLACEHOLDER


@pytest.mark.parametrize("texto", [
    "llámame al 987654321", "mi cel: +51 987 654 321 ok", "987-654-321", "987.654.321", "+51987654321",
])
def test_oculta_telefonos(texto):
    assert PHONE_PLACEHOLDER in mask_contact(texto)


def test_oculta_correos():
    assert mask_contact("escríbeme a ana.perez+x@gmail.com ya") == f"escríbeme a {EMAIL_PLACEHOLDER} ya"


@pytest.mark.parametrize("texto", [
    "https://wa.me/51987654321", "http://sitio.com/x?y=1", "www.facebook.com/ana", "wa.me/51987", "instagram.com/ana",
])
def test_oculta_enlaces(texto):
    assert LINK_PLACEHOLDER in mask_contact(texto)


@pytest.mark.parametrize("texto", [
    "S/ 550 al mes, 3 meses", "desde 2026-12-01 hasta 2027-03-01", "tengo 2 cuartos de 1500 soles",
    "cerca de la UNMSM, a 10 min", "hola, ¿sigue disponible?", "piso 3, depa 402", "mi DNI no lo doy :)",
])
def test_no_toca_texto_normal(texto):
    assert mask_contact(texto) == texto


def test_mezcla_de_contactos():
    out = mask_contact("cel 987 654 321, mail a@b.pe y https://x.io/y")
    assert "987" not in out and "a@b.pe" not in out and "x.io" not in out
