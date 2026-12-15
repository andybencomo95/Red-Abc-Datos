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
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["taxon", "region", "familia", "hospedera", "habitat",
                                          "altitud_m", "temporada", "descripcion", "fuente",
                                          "archivo", "pagina_pdf"])
        w.writeheader()
        w.writerows(todas)
    print(f"fichas totales: {len(todas)}")
    for k, v in resumen.items():
        print(f"  {k}: {v['fichas']} ({v['region']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())