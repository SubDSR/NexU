"""Contexto informativo de denuncias por distrito (SIDPOL + INEI).

Son denuncias registradas donde ocurre el hecho, no una medida del riesgo de vivir en un distrito:
los distritos comerciales y turisticos aparecen inflados y los que subregistran, rebajados.
Por eso solo se expone el dato con su fuente y periodo; no hay ranking, nivel ni filtro.
"""
from __future__ import annotations

import json
import unicodedata
from functools import lru_cache
from pathlib import Path

_RUTA = Path(__file__).resolve().parent.parent / "data" / "district_crime_context.json"


_ALIAS = {"CERCADO DE LIMA": "LIMA", "LIMA CERCADO": "LIMA", "CHOSICA": "LURIGANCHO"}


def normalizar_distrito(nombre: str) -> str:
    s = nombre.upper().replace("Ñ", "N")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    s = " ".join(s.split())
    return _ALIAS.get(s, s)


@lru_cache(maxsize=1)
def _datos() -> dict:
    return json.loads(_RUTA.read_text(encoding="utf-8"))


def obtener(distrito: str) -> dict | None:
    """Devuelve el contexto del distrito o None si no hay dato."""
    datos = _datos()
    fila = datos["distritos"].get(normalizar_distrito(distrito))
    if fila is None:
        return None
    return {
        "district": distrito.strip(),
        "reportedRate": fila["tasaPor100Mil"],
        "reportedCount": fila["denuncias"],
        "population": fila["poblacion"],
        "populationYear": datos["anioPoblacion"],
        "periodFrom": datos["periodo"]["desde"],
        "periodTo": datos["periodo"]["hasta"],
        "includedCrimes": datos["delitosIncluidos"],
        "source": datos["fuente"],
    }
