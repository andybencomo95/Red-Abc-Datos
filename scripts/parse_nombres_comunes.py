#!/usr/bin/env python3
"""Extract (scientific name, common name) pairs from Libro_Mariposas_Cornare.pdf species pages.

Layout per page: common name (top right), then genus line, then species epithet, altitude,
'Familia: X', 'Subfamilia: X', 'Tribu: X', host plants, zones, description.
"""
import csv, re, subprocess
from pathlib import Path

ROOT = Path("/home/andypc/Desktop/Carpetas/Proyecto Agente IA Mariposas")
SRC = ROOT / "Contexto/Libro_Mariposas_Cornare.pdf"
OUT = ROOT / "agente-datos/data/nombres_comunes_cornare.csv"
TXT = ROOT / "agente-datos/raw/cornare.txt"

GENUS = re.compile(r"^[A-Z][a-z]{2,}$")
EPITHET = re.compile(r"^[a-z][a-z-]{2,}$")
FAM = re.compile(r"^\s*Familia:\s*([A-Z][a-z]+)\s*$")
SUBFAM = re.compile(r"^\s*Subfamilia:\s*([A-Z][a-z]+)\s*$")
NOISE = re.compile(r"^(ZONAS|ALTAS|BAJAS|Familia|Subfamilia|Tribu|PLANTAS|HOSPEDERAS|MALPIGHIACEAE|m\.s\.n\.m\.|BAJAS|ALTAS)")

def main():
    if not TXT.exists():
        TXT.parent.mkdir(parents=True, exist_ok=True)
        TXT.write_text(subprocess.run(["pdftotext", "-layout", str(SRC), "-"], capture_output=True, text=True).stdout, encoding="utf-8")
    pages = TXT.read_text(encoding="utf-8").split("\f")
    pairs = []
    for pi, page in enumerate(pages, 1):
        lines = [l.strip() for l in page.splitlines() if l.strip()]
        fam = sub = ""
        genus = epith = common = ""
        for i, ln in enumerate(lines):
            m = FAM.match(ln)
            if m:
                fam = m.group(1)
                continue
            m = SUBFAM.match(ln)
            if m:
                sub = m.group(1)
                continue
            if GENUS.match(ln) and i + 1 < len(lines) and re.match(r"^[a-z][a-z-]{2,}(\s|$)", lines[i + 1]):
                genus = ln
                epith = lines[i + 1].split()[0]
                # common name: top-of-page right-column line (starts far right, before genus block)
                for l in page.splitlines():
                    s = l.rstrip()
                    if not s.strip():
                        continue
                    x = len(s) - len(s.lstrip())
                    if x >= 45 and len(s.strip()) >= 4 and re.search(r"[A-Za-záéíóúÁÉÍÓÚñÑ]", s.strip()):
                        cand = s.strip()
                        if not NOISE.search(cand) and "Nombre" not in cand and "Familia" not in cand and not re.match(r"^\d+$", cand):
                            common = cand
                            break
                break
        if genus and epith and common:
            pairs.append({"taxon": f"{genus} {epith}", "nombre_comun": common,
                          "family": fam, "subfamily": sub, "pagina_pdf": pi,
                          "fuente": "Libro Mariposas Cornare (guía de campo, oriente antioqueño)"})
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["taxon", "nombre_comun", "family", "subfamily", "pagina_pdf", "fuente"])
        w.writeheader()
        w.writerows(pairs)
    print("pares:", len(pairs))
    for p in pairs[:12]:
        print("  ", p["taxon"], "=", p["nombre_comun"], f"({p['family']}/{p['subfamily']})")

if __name__ == "__main__":
    main()