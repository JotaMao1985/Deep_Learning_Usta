#!/usr/bin/env python3
"""
Escribe el registro público de afirmaciones citadas de cada capítulo,
`_fuentes/afirmaciones/<capítulo>.json`, a partir de las notas de la bóveda.

Las notas viven en `investigacion/afirmaciones/*.md`, FUERA de este repositorio,
y son privadas: traen el pasaje de la fuente. Aquí se leen —nunca se escriben— y
de cada una sale una fila con lo que sí puede ser público:

    id, seccion, ancla, clave, loc, tema, leido {fecha, medio, por},
    extracto_sha256   (la huella del pasaje; el pasaje no se copia nunca)

Solo entran las notas con `clase: citada` y `estado: verificada` o `resuelta`.
`verificar_citas.js` lee el registro: toda cita de un capítulo en régimen tiene
que tener aquí su fila, y el `ancla` de cada fila tiene que seguir en el HTML.

Portado de LPF (`_plantilla/registrar_afirmaciones.py`), 2026-11-22.

Uso:
    python3 _herramientas/registrar_afirmaciones.py             # todos los capítulos con notas
    python3 _herramientas/registrar_afirmaciones.py m1c1 m1c2
    python3 _herramientas/registrar_afirmaciones.py --dry-run
    python3 _herramientas/registrar_afirmaciones.py --notas DIR --fuentes DIR   # pruebas

Devuelve 0 si escribió; 1 si alguna nota citada y verificada está incompleta (no
escribe ese capítulo); 2 si no encuentra las notas o no entiende una opción.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fuentes

SECCION_EXTRACTO = "Extracto de la fuente"
OBLIGATORIOS = ("seccion", "ancla", "clave", "loc", "tema", "leido_fecha", "leido_medio", "leido_por")


def valor_yaml(texto):
    v = texto.strip()
    if len(v) >= 2 and v[0] == v[-1] == '"':
        try:
            return json.loads(v)
        except json.JSONDecodeError:
            return v[1:-1]
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return v[1:-1].replace("''", "'")
    return v


def leer_nota(ruta):
    texto = ruta.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n?", texto, re.S)
    if not m:
        return {}, None
    props = {}
    for linea in m.group(1).split("\n"):
        p = re.match(r"([A-Za-z_][\w-]*):(.*)$", linea)
        if p:
            props[p.group(1)] = valor_yaml(p.group(2))
    s = re.search(r"^## " + re.escape(SECCION_EXTRACTO) + r"[ \t]*\n(.*?)(?=^## |\Z)",
                  texto[m.end():], re.S | re.M)
    extracto = s.group(1).strip() if s else None
    if extracto and "[!todo]" in extracto:
        extracto = None
    return props, extracto


def fila_de(ruta, props, extracto, cap):
    problemas = []
    ident = str(props.get("id", ""))
    if not re.fullmatch(re.escape(cap) + r"-s\d+-a\d+", ident):
        problemas.append(f"su `id` («{ident}») no es de la forma {cap}-sN-aNN")
    for campo in OBLIGATORIOS:
        if not str(props.get(campo, "")).strip():
            problemas.append(f"le falta `{campo}`")
    if props.get("clave") and not fuentes.CLAVE.match(str(props["clave"])):
        problemas.append(f"su `clave` («{props['clave']}») no cumple {fuentes.CLAVE.pattern}")
    if len(str(props.get("ancla", ""))) > 80:
        problemas.append("su `ancla` pasa de 80 caracteres")
    if not extracto:
        problemas.append(f"no tiene texto en «## {SECCION_EXTRACTO}»: está verificada sin pasaje")
    if props.get("verificador") != "respalda":
        problemas.append(f"su `verificador` es «{props.get('verificador', '')}», no «respalda»")
    if problemas:
        return None, problemas
    return {"id": ident, "seccion": props["seccion"], "ancla": props["ancla"], "clave": props["clave"],
            "loc": props["loc"], "tema": props["tema"],
            "leido": {"fecha": props["leido_fecha"], "medio": props["leido_medio"], "por": props["leido_por"]},
            "extracto_sha256": hashlib.sha256(extracto.encode("utf-8")).hexdigest()}, []


def main():
    opciones, args, argv, i = {}, [], sys.argv[1:], 0
    while i < len(argv):
        a = argv[i]
        if a == "--dry-run":
            opciones[a] = True
        elif a in ("--notas", "--fuentes") and i + 1 < len(argv):
            opciones[a] = argv[i + 1]
            i += 1
        elif fuentes.CAPITULO.match(a):
            args.append(a)
        else:
            print(__doc__.split("Uso:")[1].split("Devuelve")[0].rstrip(), file=sys.stderr)
            print(f"\nERROR: no se entiende «{a}»; no se escribió nada.", file=sys.stderr)
            return 2
        i += 1
    carpeta = Path(opciones.get("--notas") or fuentes.DIR_NOTAS)
    if not carpeta.is_dir():
        print(f"ERROR: no existe {carpeta}. Las notas están en la bóveda, fuera del repositorio; "
              f"con otra carpeta, use --notas DIR. No se escribió nada.", file=sys.stderr)
        return 2

    por_capitulo = {}
    for ruta in sorted(carpeta.glob("*.md")):
        props, extracto = leer_nota(ruta)
        cap = str(props.get("capitulo", "")).strip()
        if props.get("tipo") != "afirmacion" or not fuentes.CAPITULO.match(cap):
            continue
        por_capitulo.setdefault(cap, [])
        if props.get("clase") == "citada" and props.get("estado") in ("verificada", "resuelta"):
            por_capitulo[cap].append((ruta, props, extracto))
    capitulos = sorted(args or por_capitulo)
    fallos = 0
    for cap in capitulos:
        filas, problemas, vistos = [], [], {}
        for ruta, props, extracto in por_capitulo.get(cap, []):
            fila, mal = fila_de(ruta, props, extracto, cap)
            problemas += [f"{ruta.name}: {p}" for p in mal]
            if fila and fila["id"] in vistos:
                problemas.append(f"{ruta.name}: su `id` ya lo tiene {vistos[fila['id']]}")
            elif fila:
                vistos[fila["id"]] = ruta.name
                filas.append(fila)
        destino = fuentes.ruta_registro(cap, opciones.get("--fuentes"))
        if problemas:
            fallos += 1
            print(f"FALLA {cap}")
            for p in problemas:
                print(f"    ✗ {p}")
            print(f"    no se escribió {destino.name}")
            continue
        if not filas:
            print(f"=     {cap}: ninguna nota citada y verificada"
                  + (f" — queda un {destino.name} sin notas que lo respalden" if destino.exists() else ""))
            fallos += 1 if destino.exists() else 0
            continue
        texto = json.dumps({"capitulo": cap, "filas": sorted(filas, key=lambda f: f["id"])},
                           ensure_ascii=False, indent=2) + "\n"
        igual = destino.exists() and destino.read_text(encoding="utf-8") == texto
        print(f"{'=    ' if igual else 'OK   '} {cap}: {len(filas)} afirmaciones → afirmaciones/{destino.name}")
        if not igual and "--dry-run" not in opciones:
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(texto, encoding="utf-8")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
