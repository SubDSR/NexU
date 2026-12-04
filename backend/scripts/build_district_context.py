"""Genera app/data/district_crime_context.json a partir de fuentes oficiales.

Uso:
    python scripts/build_district_context.py <SIDPOL.xlsx> <poblacion_inei.htm>

Fuentes (descargar a mano; no se versionan):
  - Base de datos del SIDPOL (MININTER): https://www.gob.pe/institucion/mininter/informes-publicaciones/7304416-base-de-datos-del-sidpol-a-setiembre-del-2025
  - Poblacion proyectada por distrito (INEI): https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib0012/N53/anexo031.htm

Se cuentan las denuncias de los ultimos 12 meses de la base por distrito, solo de delitos
contra el patrimonio y contra la vida, el cuerpo y la salud, y se normalizan por 100 mil hab.
Son denuncias registradas donde ocurre el hecho: NO miden el riesgo de vivir en un distrito.
"""
from __future__ import annotations

import html
import json
import re
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
DEPARTAMENTOS = ("LIMA METROPOLITANA", "PROV. CONST. DEL CALLAO")
ALIAS = {"LURIGANCHO - CHOSICA": "LURIGANCHO"}


def normalizar(s: str) -> str:
    s = s.replace("\ufffd\x91", "N").replace("\x91", "N").replace("\ufffd", "N")
    s = "".join(c for c in unicodedata.normalize("NFD", s.upper()) if unicodedata.category(c) != "Mn")
    s = re.sub(r"\s+", " ", s).strip()
    return ALIAS.get(s, s)


def leer_poblacion(ruta: Path) -> tuple[dict[str, int], int]:
    crudo = ruta.read_bytes()
    try:
        t = crudo.decode("utf-8")
    except UnicodeDecodeError:
        t = crudo.decode("latin-1")
    t = re.sub(r"<[^>]+>", " ", html.unescape(t))
    t = t.replace("\ufffd\x91", "N")
    t = re.sub(r"\s+", " ", t)
    anio = max(int(a) for a in re.findall(r"\|\s*((?:19|20)\d\d)\s*(?=\|)", t))
    pob = {}
    patron = r"([A-ZÑ][A-ZÑ ]+?) (?:\d+ ){6}(\d+)(?= [A-Z-])"
    for m in re.finditer(patron, t):
        pob[normalizar(m.group(1))] = int(m.group(2))
    return pob, anio


def _colnum(ref: str) -> int:
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group():
        n = n * 26 + ord(ch) - 64
    return n


def leer_denuncias(ruta: Path):
    x = zipfile.ZipFile(ruta)
    ss = ["".join(e.text or "" for e in si.iter(NS + "t")) for si in ET.fromstring(x.read("xl/sharedStrings.xml")).iter(NS + "si")]
    for nombre in sorted(n for n in x.namelist() if n.startswith("xl/worksheets/sheet")):
        cab = None
        for _, el in ET.iterparse(x.open(nombre), events=("end",)):
            if el.tag != NS + "row":
                continue
            fila, pos = {}, 0
            for c in el.iter(NS + "c"):
                pos = _colnum(c.get("r")) if c.get("r") else pos + 1
                v = c.find(NS + "v")
                if v is not None:
                    fila[pos] = ss[int(v.text)] if c.get("t") == "s" else v.text
            el.clear()
            vals = [fila.get(i, "") for i in range(1, (max(fila) if fila else 0) + 1)]
            if cab is None:
                cab = vals
                if "SUB_TIPO" not in cab or "UBIGEO_HECHO" not in cab:
                    break
                continue
            yield dict(zip(cab, vals))


def main(xlsx: Path, poblacion: Path, salida: Path) -> None:
    pob, anio_pob = leer_poblacion(poblacion)
    filas = [f for f in leer_denuncias(xlsx) if f["DPTO_HECHO_NEW"] in DEPARTAMENTOS]
    periodos = sorted({(int(f["ANIO"]), int(f["MES"])) for f in filas})
    ventana = set(periodos[-12:])
    acum: dict[str, int] = defaultdict(int)
    ubigeo: dict[str, str] = {}
    nombres: dict[str, str] = {}
    for f in filas:
        if (int(f["ANIO"]), int(f["MES"])) not in ventana:
            continue
        tipo = f["TIPO"]
        k = normalizar(f["DIST_HECHO"])
        ubigeo[k] = f["UBIGEO_HECHO"].zfill(6)
        nombres[k] = f["DIST_HECHO"]
        if tipo.startswith("PATRIMONIO") or tipo.startswith("VIDA, EL CUERPO"):
            acum[k] += int(f["n_dist_ID_DGC"])
    distritos = {}
    for k, ub in sorted(ubigeo.items()):
        if k not in pob:
            # Distritos sin poblacion en la tabla del INEI (p. ej. Mi Peru, creado despues): sin dato, no se muestra.
            print(f"Omitido (sin poblacion en la tabla del INEI): {k}")
            continue
        distritos[k] = {
            "ubigeo": ub,
            "denuncias": acum[k],
            "poblacion": pob[k],
            "tasaPor100Mil": round(acum[k] / pob[k] * 100000),
        }
    inicio, fin = min(ventana), max(ventana)
    datos = {
        "fuente": "SIDPOL - Ministerio del Interior (denuncias) e INEI (poblacion proyectada)",
        "periodo": {"desde": f"{inicio[0]}-{inicio[1]:02d}", "hasta": f"{fin[0]}-{fin[1]:02d}"},
        "anioPoblacion": anio_pob,
        "delitosIncluidos": ["Contra el patrimonio", "Contra la vida, el cuerpo y la salud"],
        "distritos": distritos,
    }
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(distritos)} distritos, periodo {datos['periodo']}, escrito en {salida}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    destino = Path(__file__).resolve().parent.parent / "app" / "data" / "district_crime_context.json"
    main(Path(sys.argv[1]), Path(sys.argv[2]), destino)
