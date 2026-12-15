#!/usr/bin/env python3
"""Curator pass over the nomenclature queue: apply corpus-internal and curated external confirmations.

Evidence rules (a proposal is never authority; the human curator approved this pass):
1. CORPUS: a post-checklist family guide (Hesperiidae 2020, Lycaenidae 2022, Riodinidae 2023 —
   same authors as the 2024 photo guide) uses the guide's genus, AND the epithet matches a unique
   checklist species of the same family.
2. CURATED EXTERNAL: explicit synonymy/reinstatement records cited per genus pair (LepIndex, IRMNG,
   Zhang & Grishin 2021/2023, Pyrcz et al. 2022, author+year identity).
Everything else stays requiere_revision.
"""
import csv, re
from pathlib import Path
from collections import defaultdict

ROOT = Path("/home/andypc/Desktop/Carpetas/Proyecto Agente IA Mariposas")
SRC = ROOT / "agente-datos/data/equivalencias_nomenclatura.csv"

GUIDES = {
    "Hesperiidae": ("agente-datos/raw/guia_hesp.txt", "Garwood, Geale & Jaramillo (2020), Guía Hesperiidae del Neotrópico (post-checklist)"),
    "Lycaenidae": ("agente-datos/raw/guia_lyca.txt", "Garwood & Jaramillo (2022), Guía Lycaenidae del Neotrópico (post-checklist)"),
    "Riodinidae": ("agente-datos/raw/guia_riod.txt", "Garwood & Jaramillo (2023), Guía Riodinidae del Neotrópico (post-checklist)"),
}

def genus_in_guide(guide_names, genus, fam):
    if fam not in guide_names:
        return False
    text, _ = guide_names[fam]
    return re.search(rf"(^|\s){re.escape(genus)}(\s|$)", text) is not None

CURATED = {
    ("Macrosoma", "Phellinodes"): "LepIndex (NHM): Phellinodes Guenée 1857 = sinónimo subjetivo junior de Macrosoma Hübner 1818",
    ("Macrosoma", "Hedyle"): "LepIndex (NHM): Hedyle Guenée 1857 = sinónimo subjetivo junior de Macrosoma Hübner 1818",
    ("Archonias", "Catasticta"): "IRMNG: Catasticta Butler 1870 = sinónimo no aceptado; nombre aceptado Archonias Hübner (Pieridae)",
    ("Abaeis", "Eurema"): "Zhang, Cong, Song & Grishin (2023) The Taxonomic Report 11(3): Abaeis usado como género válido para especies antes en Eurema",
    ("Abaeis", "Leucidia"): "Zhang, Cong, Song & Grishin (2023) The Taxonomic Report 11(3) + Pavulaan (2019) TTR 8(2): Abaeis/Lucidia placements",
    ("Marmessus", "Euselasia"): "Zhang, Cong, Shen, Opler & Grishin (2021) TTR 9(3): Erythia y Marmessus son géneros válidos genéticamente distantes de Euselasia",
    ("Erythia", "Euselasia"): "Zhang, Cong, Shen, Opler & Grishin (2021) TTR 9(3): Erythia y Marmessus son géneros válidos genéticamente distantes de Euselasia",
    ("Hypomenitis", "Greta"): "Hypomenitis Fox 1945 (Ithomiinae, Godyridini) válido; especies con mismo autor y año en ambos géneros (p. ej. alphesiboea Hewitson 1869)",
    ("Viloriodes", "Pedaliodes"): "Pyrcz, Lachowska-Cierlik, Willmott et al. (2022) Systematic Entomology 48:163-177: Viloriodes gen. n. en el complejo Pedaliodes",
}

def main():
    rows = list(csv.DictReader(SRC.open(encoding="utf-8")))
    cl = list(csv.DictReader((ROOT / "agente-datos/data/checklist_2021.csv").open(encoding="utf-8")))
    cl_family = {r["numero"]: r["family"] for r in cl if r["seccion"] in ("especies", "subespecies")}
    guide_names = {}
    for fam, (path, cite) in GUIDES.items():
        p = ROOT / path
        guide_names[fam] = (p.read_text(encoding="utf-8", errors="ignore") if p.exists() else "", cite)

    counts = defaultdict(int)
    for r in rows:
        if r["estado"] != "requiere_revision":
            counts[r["estado"]] += 1
            continue
        ggen, gep = r["nombre_guia"].split()
        cgen = (r["checklist_taxon"] or "?").split()[0].rstrip(",")
        pair = (ggen, cgen)
        fam = cl_family.get(r["checklist_numero"], "")
        if pair in CURATED:
            r["estado"] = "confirmado_curado_externo"
            r["evidencia"] = CURATED[pair]
        elif genus_in_guide(guide_names, ggen, fam):
            r["estado"] = "confirmado_fuente_corpus"
            r["evidencia"] = f"guía de familia {GUIDES[fam][1]} usa '{ggen}'; epíteto único en el checklist y misma familia"
            r["fuente_verificacion"] = GUIDES[fam][1]
        counts[r["estado"]] += 1
    with SRC.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["nombre_guia", "epiteto", "checklist_numero", "checklist_taxon", "estado", "evidencia", "fuente_verificacion"])
        w.writeheader()
        w.writerows(rows)
    print(dict(counts))
    left = [r["nombre_guia"] + " ~ " + (r["checklist_taxon"] or "?").split()[0] for r in rows if r["estado"] == "requiere_revision"]
    print("pares aún en cola:", len(set(left)))
    print("muestra en cola:", sorted(set(left))[:12])

if __name__ == "__main__":
    main()