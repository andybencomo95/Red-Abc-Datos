#!/usr/bin/env python3
"""Extract per-species diagnostic characters from the regional catalogs (cycle 3 corpus).

Each regional document supplies region-level evidence (department), plus host plant, habitat,
altitude, season and description when the document prints them. Output: caracteres_regionales.csv
with the source file for every field's document (S6: nothing comes from outside the corpus).
"""
import csv
import re
import sys
import unicodedata
from pathlib import Path

RAW = Path("/home/andypc/Desktop/Carpetas/Proyecto Agente IA Mariposas/agente-datos/raw/regionales")
OUT = Path("/home/andypc/Desktop/Carpetas/Proyecto Agente IA Mariposas/agente-datos/data/caracteres_regionales.csv")

DOCS = {
    "cordillera.txt": ("Cordillera Central", "Guía de campo Mariposas Comunes de la Cordillera Central (García-Robledo, Constantino, Heredia & Kattan)"),
    "cesar.txt": ("Cesar", "Lepidópteros de Corpocesar (mariposas)"),
    "atlantico.txt": ("Atlántico", "Mariposas asociadas a fragmentos de bosque seco tropical en el Atlántico (Montero, Moreno & Gutiérrez, 2009)"),
    "sucre.txt": ("Sucre", "Diversidad de mariposas diurnas en la Reserva Forestal Protectora Serranía de Coraza (Mercado, 2017)"),
    "santander.txt": ("Santander", "Mariposas Acraeini del Departamento de Santander (Villalobos-Moreno & Salazar, 2020)"),
    "buga.txt": ("Valle del Cauca", "Diversidad de mariposas diurnas del Parque Natural Regional El Vínculo, Buga (Gaviria-Ortiz & Henao-Bañol, 2011)"),
    "valle.txt": ("Valle del Cauca", "Mariposas del Valle del Cauca (Galvis, Perdomo & Chacón)"),
    "santamaria.txt": ("Boyacá", "Santa María, mariposas alas y color (Andrade-C., Campos-Salazar, González-Montaña & Pulido-B., 2007)"),
    "rogitama.txt": ("Boyacá", "Catálogo ilustrado de las mariposas de la Reserva Rogitama, Arcabuco (Pulido-B., Parrales & Gil, 2010)"),
    "occboyaca.txt": ("Boyacá", "Inventario preliminar de mariposas del occidente de Boyacá (Fedesmeraldas & Acodes, 2018)"),
    "cornare.txt": ("Antioquia", "Mariposas del oriente antioqueño, guía de campo (Jaramillo & Restrepo)"),
    "alas.txt": ("Colombia", "Alas que cuentan historias: mariposas de Colombia (2024)"),
}

NOMBRE = re.compile(r"\b([A-Z][a-z]{2,})\s+([a-z][a-z-]{3,})(?:\s+([a-z][a-z-]{3,}))?\b")
FAMILIA = re.compile(r"Familia:?\s*([A-Z][a-z]+)", re.UNICODE)
HOSPEDERA = re.compile(r"(?:planta[s]? hospedera[s]?|hospedera[s]?|se alimenta[n]? de|plantas de)[:\s]+([^.\n]{3,120})", re.UNICODE | re.IGNORECASE)
HABITAT = re.compile(r"(?:h[aá]bitat|bosques?|ecosistema)[:\s]+([^.\n]{3,120})", re.UNICODE | re.IGNORECASE)
ALTITUD = re.compile(r"(\d{2,4})\s*(?:m\.s\.n\.m\.|m\s*s\.?n\.?m\.?|metros|m\b)", re.UNICODE | re.IGNORECASE)
MESES = re.compile(r"\b(enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\b", re.IGNORECASE)


def sin_acentos(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def limpiar(texto):
    return " ".join(texto.split())


# --- T9: regional evidence from the national guides -------------------------------
# The national guides print, next to each photo, `CO-<locality code>, [alt] [month]`
# and have a locality-code -> department table. Parsing is structural per guide: the
# same code is not merged across guides (e.g. `Afl` differs between guides) and codes
# mapping to more than one department in one guide are excluded instead of guessed.
DATA = Path("/home/andypc/Desktop/Carpetas/Proyecto Agente IA Mariposas/agente-datos/data")
RAW_GUIAS = RAW.parent
CHECKLIST = DATA / "checklist_2021.csv"
EQUIVALENCIAS = DATA / "equivalencias_nomenclatura.csv"

GUIAS = {
    "fotoguia_2024.txt": {
        "tabla": "2col",
        "cita": "Garwood K., Jaramillo J.G. (2024). Foto guía de Mariposas de Colombia/ Photo guide to the Butterflies of Colombia (Lepidoptera: Papilionoidea). BioButterfly Database. Edición especial COP 16, 1.247 pp.",
    },
    "guia_hesp.txt": {
        "tabla": "1col",
        "cita": "Garwood K., Geale D., Jaramillo J.G. (2020). Guía de las mariposas Hesperiidae del Neotrópico – Guide to the Neotropical Skippers. BioButterfly Database, 1ª versión, 27 ago 2020.",
    },
    "guia_lyca.txt": {
        "tabla": "1col",
        "cita": "Garwood K., Jaramillo J.G. (2022). Guía de Mariposas Lycaenidae del Neotrópico – Butterfly guide to the Lycaenidae of the Neotropic. BioButterfly Database, 2 mar 2022, 145 pp.",
    },
}

DEPARTAMENTOS = [
    "Amazonas", "Antioquia", "Arauca", "Atlántico", "Bolívar", "Boyacá", "Caldas",
    "Caquetá", "Casanare", "Cauca", "Cesar", "Chocó", "Córdoba", "Cundinamarca",
    "Guainía", "Guaviare", "Huila", "La Guajira", "Magdalena", "Meta", "Nariño",
    "Norte de Santander", "Putumayo", "Quindío", "Risaralda", "Santander", "Sucre",
    "Tolima", "Valle del Cauca", "Vaupés", "Vichada", "Bogotá",
]

SEG = re.compile(r"\S+(?: \S+)*")
MESES_CODIGO = {
    "Ene": "enero", "Feb": "febrero", "Mar": "marzo", "Abr": "abril",
    "May": "mayo", "Jun": "junio", "Jul": "julio", "Ago": "agosto",
    "Sep": "septiembre", "Oct": "octubre", "Nov": "noviembre", "Dic": "diciembre",
}
INFO_CO = re.compile(
    r"^CO-(?P<code>[^\s,;]{0,8}),\s*"
    r"(?:(?P<alt>\d{1,4}(?:\s*[-–]\s*\d{1,4})?)\s*m\s*)?"
    r"(?:(?P<mon>" + "|".join(MESES_CODIGO) + r")\d{2}|-)?$"
)
TB_CODE = re.compile(r"[A-ZÁÉÍÓÚÑ][A-Za-zÁÉÍÓÚÑáéíóúñ0-9]{1,4}")
FILA_1COL = re.compile(r"^\s{0,10}(" + TB_CODE.pattern + r")\s+(.*)$")
NAME_SHAPE = re.compile(r"^([A-Z][a-z]{2,})\s+([a-z][a-z-]{2,})(?:\s|$)")
COLOMBIA_HDR = re.compile(r"^\s*Colombia\s{2,}CO\s*$")
COUNTRY_HDR = re.compile(
    r"^\s*([A-ZÁÉÍÓÚ][A-Za-zÁÉÍÓÚÑáéíóúñ.\s]{2,30}?)\s{2,}([A-Z]{2})\s*$"
)
NUMERICO = re.compile(r"[\d\s\-–]+")


def clave_texto(texto):
    return " ".join(sin_acentos((texto or "").lower()).split())


def cargar_checklist():
    taxa, familias = {}, {}
    with CHECKLIST.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("seccion") not in ("especies", "subespecies"):
                continue
            toks = (row.get("taxon_autor_anio") or "").split()
            if len(toks) < 2:
                continue
            clave = clave_texto(" ".join(toks[:2]))
            if clave not in taxa:
                taxa[clave] = " ".join(toks[:2])
                familias[clave] = row.get("family", "") or ""
    return taxa, familias


def cargar_equivalencias(taxa):
    equivalencias = {}
    if not EQUIVALENCIAS.exists():
        return equivalencias
    with EQUIVALENCIAS.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if not (row.get("estado") or "").lower().startswith("confirmado"):
                continue
            guia = (row.get("nombre_guia") or "").split()
            checklist = (row.get("checklist_taxon") or "").split()
            if len(guia) < 2 or len(checklist) < 2:
                continue
            clave_guia = clave_texto(" ".join(guia[:2]))
            clave_checklist = clave_texto(" ".join(checklist[:2]))
            if clave_checklist in taxa:
                equivalencias[clave_guia] = clave_checklist
    return equivalencias


_DEPT_NORM = {clave_texto(d): d for d in DEPARTAMENTOS}
_DEPT_RE = re.compile(
    r"\b(" + "|".join(re.escape(k) for k in sorted(_DEPT_NORM, key=len, reverse=True)) + r")\b"
)


def departamento_en(texto):
    """Departamento mencionado (el último de la localidad, p.ej. `Municipio, Depto`)."""
    normalizado = clave_texto(texto)
    mejor = None
    for m in _DEPT_RE.finditer(normalizado):
        if mejor is None or m.end() >= mejor[0]:
            mejor = (m.end(), _DEPT_NORM[m.group(1)])
    return mejor[1] if mejor else None


def leer_info(segmento):
    """Parses a `CO-code, alt month` photo-info segment; returns None if not evidence."""
    m = INFO_CO.match((segmento or "").strip())
    if not m:
        return None
    code = m.group("code") or ""
    if not code or code.upper() == "ND":
        return None
    alt = (m.group("alt") or "").replace(" ", "").replace("–", "-")
    return {"code": code, "altitud_m": alt, "mes": m.group("mon") or ""}


def codigos_usados(texto):
    out = set()
    for linea in texto.splitlines():
        for m in SEG.finditer(linea):
            info = leer_info(m.group())
            if info:
                out.add(info["code"])
    return out


def parsear_tabla_1col(texto):
    """Locality table in one column (Hesperiidae/Lycaenidae guides) -> (map, conflicts)."""
    lines = texto.splitlines()
    starts = [i for i, l in enumerate(lines) if COLOMBIA_HDR.match(l)]
    if not starts:
        return {}, {}
    filas = {}
    pendiente = None
    for i in range(starts[0] + 1, len(lines)):
        linea = lines[i]
        if COLOMBIA_HDR.match(linea):
            pendiente = None
            continue
        hm = COUNTRY_HDR.match(linea)
        if hm and hm.group(2) != "CO" and hm.group(1).strip() not in ("Ubicación", "Altura Min- Max m"):
            break
        if hm and hm.group(1).strip() in ("Ubicación", "Altura Min- Max m"):
            pendiente = None
            continue
        m = FILA_1COL.match(linea)
        if m:
            code, resto = m.group(1), m.group(2)
            if code.upper() == "ND":
                pendiente = None
                continue
            depto = departamento_en(resto)
            filas.setdefault(code, set())
            if depto:
                filas[code].add(depto)
            pendiente = (code, depto is not None)
            continue
        # continuation line for a row whose department wrapped to the next line
        if pendiente and not pendiente[1] and linea.strip() and len(linea.strip()) < 80:
            if not re.match(r"^(Abreviaci|Ubicaci|Altura|BioButterfly|Página|Pagina)", linea.strip(), re.I):
                depto = departamento_en(linea)
                if depto:
                    filas[pendiente[0]].add(depto)
                    pendiente = (pendiente[0], True)
    conflictos = {k: sorted(v) for k, v in filas.items() if len(v) > 1}
    mapa = {k: next(iter(v)) for k, v in filas.items() if len(v) == 1}
    return mapa, conflictos


def parsear_tabla_2col(texto):
    """Two-column locality table (Foto-guía 2024) -> (map, conflicts)."""
    lines = texto.splitlines()
    starts = [i for i, l in enumerate(lines) if COLOMBIA_HDR.match(l)]
    if not starts:
        return {}, {}
    entradas = []
    pendiente = {"L": None, "R": None}
    for i in range(starts[0] + 1, len(lines)):
        linea = lines[i]
        if not linea.strip():
            pendiente = {"L": None, "R": None}
            continue
        if COLOMBIA_HDR.match(linea):
            pendiente = {"L": None, "R": None}
            continue
        hm = COUNTRY_HDR.match(linea)
        if hm and hm.group(2) != "CO" and hm.group(1).strip() not in ("Ubicación", "Altura Min- Max m"):
            break
        if hm and hm.group(1).strip() in ("Ubicación", "Altura Min- Max m"):
            pendiente = {"L": None, "R": None}
            continue
        for m in SEG.finditer(linea):
            x, seg = m.start(), m.group().strip()
            if not seg:
                continue
            code = seg.split()[0]
            lado = "L" if x < 70 else "R"
            es_entrada = (
                (x <= 1 or 76 <= x <= 85)
                and bool(TB_CODE.fullmatch(code))
                and not NUMERICO.fullmatch(seg)
            )
            if es_entrada:
                resto = seg[len(code):].strip()
                entradas.append([code, resto, lado])
                pendiente[lado] = len(entradas) - 1
            elif NUMERICO.fullmatch(seg):
                continue
            elif pendiente[lado] is not None:
                previo = entradas[pendiente[lado]][1]
                entradas[pendiente[lado]][1] = (previo + " " + seg).strip()
    filas = {}
    for code, contenido, _lado in entradas:
        if code.upper() == "ND":
            continue
        depto = departamento_en(contenido)
        filas.setdefault(code, set())
        if depto:
            filas[code].add(depto)
    conflictos = {k: sorted(v) for k, v in filas.items() if len(v) > 1}
    mapa = {k: next(iter(v)) for k, v in filas.items() if len(v) == 1}
    return mapa, conflictos


def extraer_guias(taxa, familias, equivalencias):
    """Extract species+department+altitude/month evidence from the national guides."""
    registros = []
    resumen = {}
    for nombre, config in GUIAS.items():
        ruta = RAW_GUIAS / nombre
        if not ruta.exists():
            continue
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        usados = codigos_usados(texto)
        if config["tabla"] == "2col":
            mapa, conflictos = parsear_tabla_2col(texto)
        else:
            mapa, conflictos = parsear_tabla_1col(texto)
        mapa = {k: v for k, v in mapa.items() if k in usados}
        conteo = {"info": 0, "sin_nombre": 0, "sin_mapa": 0, "no_checklist": 0, "ok": 0}
        for num_pagina, pagina in enumerate(texto.split("\f"), 1):
            lineas = pagina.splitlines()
            segmentos = [[(m.start(), m.group().strip()) for m in SEG.finditer(ln)] for ln in lineas]
            for li, segs in enumerate(segmentos):
                for x, seg in segs:
                    info = leer_info(seg)
                    if not info:
                        continue
                    conteo["info"] += 1
                    nombre_impreso = None
                    for lj in range(li - 1, max(-1, li - 6), -1):
                        candidatos = []
                        for nx, ns in segmentos[lj]:
                            if abs(nx - x) <= 6:
                                nm = NAME_SHAPE.match(ns)
                                if nm:
                                    candidatos.append((abs(nx - x), nx, nm))
                        if candidatos:
                            _, _nx, nm = min(candidatos, key=lambda c: (c[0], c[1]))
                            nombre_impreso = nm.group(1) + " " + nm.group(2)
                            break
                    if not nombre_impreso:
                        conteo["sin_nombre"] += 1
                        continue
                    clave_impresa = clave_texto(nombre_impreso)
                    if clave_impresa in taxa:
                        clave = clave_impresa
                    elif clave_impresa in equivalencias:
                        clave = equivalencias[clave_impresa]
                    else:
                        conteo["no_checklist"] += 1
                        continue
                    depto = mapa.get(info["code"])
                    if not depto:
                        conteo["sin_mapa"] += 1
                        continue
                    conteo["ok"] += 1
                    registros.append({
                        "clave": clave,
                        "taxon": taxa[clave],
                        "region": depto,
                        "familia": familias.get(clave, ""),
                        "altitud_m": info["altitud_m"],
                        "temporada": MESES_CODIGO.get(info["mes"], ""),
                        "mes": info["mes"],
                        "fuente": config["cita"],
                        "archivo": nombre,
                        "pagina": num_pagina,
                    })
        resumen[nombre] = {
            "usados": len(usados),
            "mapeados": len(mapa),
            "conflictos": conflictos,
            "conteo": conteo,
        }
    return registros, resumen


def construir_filas_guias(registros, existentes):
    """One row per (checklist species, department); skip pairs already in the corpus."""
    por_par = {}
    for rec in registros:
        par = (rec["clave"], rec["region"])
        if par in existentes:
            continue
        fila = por_par.setdefault(par, {
            "taxon": rec["taxon"], "region": rec["region"],
            "familia": rec["familia"], "hospedera": "", "habitat": "",
            "altitud_m": "", "temporada": "", "descripcion": "",
            "_fuentes": [], "_archivos": [], "_paginas": [], "_alt": [], "_meses": set(),
        })
        if rec["fuente"] not in fila["_fuentes"]:
            fila["_fuentes"].append(rec["fuente"])
        if rec["archivo"] not in fila["_archivos"]:
            fila["_archivos"].append(rec["archivo"])
        if rec["pagina"] not in fila["_paginas"]:
            fila["_paginas"].append(rec["pagina"])
        if rec["altitud_m"] and rec["altitud_m"] not in fila["_alt"]:
            fila["_alt"].append(rec["altitud_m"])
        if rec["temporada"]:
            fila["_meses"].add(rec["temporada"])
    filas = []
    for par in sorted(por_par):
        fila = por_par[par]
        fila["altitud_m"] = ";".join(fila["_alt"][:3])
        fila["temporada"] = ";".join(sorted(fila["_meses"]))
        fila["fuente"] = " | ".join(fila["_fuentes"])
        fila["archivo"] = ";".join(fila["_archivos"])
        fila["pagina_pdf"] = ";".join(str(p) for p in sorted(fila["_paginas"])[:6])
        for privado in ("_fuentes", "_archivos", "_paginas", "_alt", "_meses"):
            fila.pop(privado)
        filas.append(fila)
    return filas


def extraer(archivo, region, cita):
    paginas = archivo.read_text(encoding="utf-8", errors="ignore").split("\f")
    filas = []
    vistos = set()
    for pi, pagina in enumerate(paginas, 1):
        lineas = pagina.splitlines()
        for i, linea in enumerate(lineas):
            linea = linea.strip()
            m = NOMBRE.search(linea)
            if not m or m.start() > 12:
                continue
            nombre = " ".join(g for g in m.groups() if g)
            if nombre in vistos or nombre.split()[0] in ("Familia", "Subfamilia"):
                continue
            bloque = " ".join(lineas[i:i + 14])
            fam = FAMILIA.search(bloque)
            hosp = HOSPEDERA.search(bloque)
            hab = HABITAT.search(bloque)
            alt = ALTITUD.search(bloque)
            meses = sorted({mes.lower() for mes in MESES.findall(bloque)})
            desc = ""
            for l in lineas[i + 1:i + 10]:
                t = l.strip()
                if len(t) > 60 and not re.search(r"Familia|Subfamilia|Tribu|Foto:", t):
                    desc = t
                    break
            if not (fam or hosp or hab or alt or meses or desc):
                continue
            vistos.add(nombre)
            filas.append({
                "taxon": nombre,
                "region": region,
                "familia": fam.group(1) if fam else "",
                "hospedera": limpiar(hosp.group(1))[:120] if hosp else "",
                "habitat": limpiar(hab.group(1))[:120] if hab else "",
                "altitud_m": alt.group(1) if alt else "",
                "temporada": ";".join(meses)[:80],
                "descripcion": limpiar(desc)[:220],
                "fuente": cita,
                "archivo": archivo.name,
                "pagina_pdf": pi,
            })
    return filas


def main():
    todas = []
    resumen = {}
    for nombre, (region, cita) in DOCS.items():
        archivo = RAW / nombre
        if not archivo.exists():
            continue
        filas = extraer(archivo, region, cita)
        resumen[nombre] = {"region": region, "fichas": len(filas)}
        todas += filas
    legacy = len(todas)

    taxa, familias = cargar_checklist()
    equivalencias = cargar_equivalencias(taxa)
    existentes = set()
    for row in todas:
        toks = (row.get("taxon") or "").split()
        if len(toks) < 2:
            continue
        clave = clave_texto(" ".join(toks[:2]))
        if clave in taxa and row.get("region") != "Colombia":
            existentes.add((clave, row["region"]))
    registros, resumen_guias = extraer_guias(taxa, familias, equivalencias)
    filas_guias = construir_filas_guias(registros, existentes)
    todas += filas_guias

    campos = ["taxon", "region", "familia", "hospedera", "habitat",
              "altitud_m", "temporada", "descripcion", "fuente",
              "archivo", "pagina_pdf"]
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(todas)
    print(f"fichas totales: {len(todas)} (legacy {legacy} + guias {len(filas_guias)})")
    for k, v in resumen.items():
        print(f"  {k}: {v['fichas']} ({v['region']})")
    print(f"guias: {len(registros)} registros -> {len(filas_guias)} pares nuevos")
    for k, v in resumen_guias.items():
        print(f"  {k}: usados={v['usados']} mapeados={v['mapeados']} "
              f"conflictos={v['conflictos']} {v['conteo']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())