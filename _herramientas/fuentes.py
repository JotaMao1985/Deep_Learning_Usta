#!/usr/bin/env python3
"""Lo que comparten los guiones de fuentes: rutas, la forma de la clave y la
lista blanca de campos que se publican. Portado de LPF (`_plantilla/fuentes.py`),
sin la parte de estampado: aquí las listas las genera `refs_js.py`.
"""
import json
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
MATERIAL = AQUI.parent
RAIZ = MATERIAL.parent                      # la bóveda (privada)
DIR_FUENTES = MATERIAL / "_fuentes"
DIR_NOTAS = RAIZ / "investigacion" / "afirmaciones"
ARCHIVO_REFERENCIAS = "referencias.json"

CLAVE = re.compile(r"^[a-z][a-z0-9_-]*$")
CAPITULO = re.compile(r"^m[1-3]c[1-9]$")

# Solo esto sale al repositorio público. Resúmenes, notas y rutas de adjuntos, no.
CAMPOS_PERMITIDOS = (
    "id", "type",
    "author", "editor", "translator", "collection-editor", "container-author",
    "title", "title-short", "container-title", "collection-title",
    "collection-number", "publisher", "publisher-place",
    "issued", "accessed", "original-date",
    "edition", "volume", "issue", "page", "number", "number-of-volumes",
    "genre", "medium", "archive", "authority", "section", "event-title", "event-place", "version",
    "DOI", "ISBN", "ISSN", "URL", "language",
)


def ruta_referencias(directorio=None):
    return Path(directorio or DIR_FUENTES) / ARCHIVO_REFERENCIAS


def ruta_registro(capitulo, directorio=None):
    return Path(directorio or DIR_FUENTES) / "afirmaciones" / f"{capitulo}.json"


def filtrar_entrada(csl):
    return {k: csl[k] for k in CAMPOS_PERMITIDOS if csl.get(k) not in (None, "", [], {})}


def serializar_referencias(entradas):
    """Ordenado por id y con sangría: el `git diff` muestra qué fuente cambió."""
    return json.dumps(sorted(entradas, key=lambda e: e["id"]), ensure_ascii=False, indent=2) + "\n"


def problemas_del_archivo(entradas):
    """[(clave, problema, clase)]: 'forma' falla siempre; 'verificable' solo es grave si se cita."""
    salida, vistos = [], set()
    for e in entradas:
        i = str(e.get("id"))
        if i in vistos:
            salida.append((i, "la clave está repetida", "forma"))
        vistos.add(i)
        if not CLAVE.match(i):
            salida.append((i, f"la clave no cumple {CLAVE.pattern}", "forma"))
        if not (e.get("author") or e.get("editor")):
            salida.append((i, "no tiene autor", "verificable"))
        if not str(e.get("title", "")).strip():
            salida.append((i, "no tiene título", "verificable"))
        if not (e.get("DOI") or e.get("ISBN") or e.get("URL")):
            salida.append((i, "no tiene identificador (DOI, ISBN o URL)", "verificable"))
        if e.get("URL") and not e.get("DOI") and not e.get("accessed") and e.get("type") in (
                "webpage", "dataset", "software", "post-weblog"):
            salida.append((i, "es una página sin fecha de consulta", "verificable"))
    return salida
