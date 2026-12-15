#!/usr/bin/env python3
"""Curator pass 2 (corrected): prove each remaining pair by resolving BOTH names in the GBIF backbone.

A pair is confirmed when the GBIF backbone resolves the guide name and the checklist name to the
same accepted usage (same usageKey, or one name's acceptedUsageKey equals the other's usageKey).
That is taxonomic equivalence evidence, independent of which combination each document prefers.
Nothing is auto-applied: the file stays a curator proposal until a human approves the update.
"""
import csv, json, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path("/home/andypc/Desktop/Carpetas/Proyecto Agente IA Mariposas")
SRC = ROOT / "agente-datos/data/equivalencias_nomenclatura.csv"
COLS = ["nombre_guia", "epiteto", "checklist_numero", "checklist_taxon", "estado", "evidencia", "fuente_verificacion"]
API = "https://api.gbif.org/v1/species/match"

def gbif(name):
    q = urllib.parse.urlencode({"name": name, "kingdom": "Animalia"})
    try:
        with urllib.request.urlopen(f"{API}?{q}", timeout=20) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        return {"error": str(e)}

def save(rows):
    with SRC.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)

def main():
    rows = list(csv.DictReader(SRC.open(encoding="utf-8")))
    done = ok = 0
    for r in rows:
        if r["estado"] != "requiere_revision" or not r["checklist_taxon"]:
            continue
        g = gbif(r["nombre_guia"])
        c = gbif(r["checklist_taxon"].split(";")[0].strip())
        done += 1
        if g.get("error") or c.get("error"):
            r["evidencia"] += " |GBIF: error de consulta|"
            continue
        gk, ck = g.get("usageKey"), c.get("usageKey")
        ga, ca = g.get("acceptedUsageKey"), c.get("acceptedUsageKey")
        same = bool(gk and ck and (gk == ck or (ga and ga == ck) or (ca and ca == gk) or (ga and ca and ga == ca)))
        ev = (f"GBIF: guia->{g.get('scientificName')} (key {gk}, aceptado {ga}, status {g.get('status')}); "
              f"checklist->{c.get('scientificName')} (key {ck}, aceptado {ca}, status {c.get('status')})")
        if same:
            r["estado"] = "confirmado_externo_gbif"
            r["evidencia"] = ev + " | mismo taxón aceptado en GBIF"
            r["fuente_verificacion"] = "GBIF backbone species/match (consulta del curador)"
            ok += 1
        else:
            r["evidencia"] += " |" + ev + " | GBIF no resuelve a un mismo taxón"
        if done % 10 == 0:
            save(rows)
        time.sleep(0.2)
    save(rows)
    counts = {}
    for r in rows:
        counts[r["estado"]] = counts.get(r["estado"], 0) + 1
    print("pares consultados:", done, "| confirmados por GBIF:", ok)
    print(json.dumps(counts, ensure_ascii=False, indent=1))
    left = sorted({r["nombre_guia"].split()[0] + " ~ " + (r["checklist_taxon"] or "?").split()[0]
                   for r in rows if r["estado"] == "requiere_revision"})
    print("aún en cola:", len(left))
    print(left[:15])

if __name__ == "__main__":
    main()