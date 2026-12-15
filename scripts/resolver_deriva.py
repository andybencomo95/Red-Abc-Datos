#!/usr/bin/env python3
"""Resolve guide↔checklist nomenclature drift into a curator-review file (S13 model: propose, human approves).

Evidence levels:
- confirmado: the checklist itself records the guide's genus as the previous genus (or current genus)
  of a species with the same epithet, and the epithet is unique in the checklist species list.
- requiere_revision: only an epithet match (homonym risk) — a curator must confirm with the corpus
  family guides (Hesperiidae 2020, Riodinidae 2023, Lycaenidae 2022) before any use.
Never auto-applied: this file is a proposal, not authority.
"""
import csv, json
from pathlib import Path
from collections import defaultdict

ROOT = Path("/home/andypc/Desktop/Carpetas/Proyecto Agente IA Mariposas")
OUT = ROOT / "agente-datos/data/equivalencias_nomenclatura.csv"

def main():
    guide = list(csv.DictReader((ROOT / "agente-datos/data/fotoguia_indice.csv").open(encoding="utf-8")))
    cl = list(csv.DictReader((ROOT / "agente-datos/data/checklist_2021.csv").open(encoding="utf-8")))
    especies = [r for r in cl if r["seccion"] == "especies"]
    by_epithet = defaultdict(list)
    for r in especies:
        toks = r["taxon_autor_anio"].split()
        if len(toks) >= 2:
            by_epithet[toks[1]].append(r)

    rows = []
    for g in guide:
        if g["nivel"] != "revisar_nomenclatura":
            continue
        gen, ep = g["taxon"].split()
        cands = by_epithet.get(ep, [])
        unico = len(cands) == 1
        strong = None
        for c in cands:
            prev = c["genero_anterior"].strip()
            head = c["taxon_autor_anio"].split()[0]
            if prev == gen or head == gen:
                strong = c
                break
        if strong and unico:
            estado, evidencia = "confirmado", f"checklist registra '{gen}' como género anterior/vigente de '{strong['taxon_autor_anio'].split()[0]} {ep}'"
            num = strong["numero"]
        elif unico:
            estado, evidencia = "requiere_revision", "coincide sólo el epíteto (único en el checklist); sin evidencia de género anterior"
            num = cands[0]["numero"]
        else:
            estado, evidencia = "requiere_revision", f"epíteto ambiguo: {len(cands)} especies del checklist lo comparten"
            num = ""
        rows.append({
            "nombre_guia": g["taxon"], "epiteto": ep,
            "checklist_numero": num,
            "checklist_taxon": (next((c["taxon_autor_anio"] for c in cands if c["numero"] == num), "") if num else "; ".join(c["taxon_autor_anio"] for c in cands[:3])),
            "estado": estado, "evidencia": evidencia,
            "fuente_verificacion": "contexto: guías de familia 2020-2023 (Hesperiidae/Riodinidae/Lycaenidae) + columna género anterior del checklist",
        })
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["nombre_guia", "epiteto", "checklist_numero", "checklist_taxon", "estado", "evidencia", "fuente_verificacion"])
        w.writeheader()
        w.writerows(rows)
    counts = defaultdict(int)
    for r in rows:
        counts[r["estado"]] += 1
    print(json.dumps(dict(counts), ensure_ascii=False, indent=1))
    for r in rows[:6]:
        print("  ", r["nombre_guia"], "->", r["estado"], "|", r["evidencia"][:70])

if __name__ == "__main__":
    main()