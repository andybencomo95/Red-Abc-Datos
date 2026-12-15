#!/usr/bin/env python3
"""Index the 2024 Colombia photo guide: species -> pages, cross-referenced with the checklist.

Text layer exists (no OCR needed). Each page holds a 3x3 grid of photos with species caption,
locality code and photographer initials; page header carries family/subfamily/tribe.
"""
import csv, json, re
from pathlib import Path
from collections import defaultdict

ROOT = Path("/home/andypc/Desktop/Carpetas/Proyecto Agente IA Mariposas")
SRC = ROOT / "agente-datos/raw/fotoguia_2024.txt"
OUT = ROOT / "agente-datos/data"

CAND = re.compile(r"\b([A-Z][a-z]{2,})\s+([a-z][a-z-]{2,})(?:\s+([a-z][a-z-]{3,}))?\b")
def is_filler(line):
    """True when every remaining token is short (photographer code, 'f', numbers, punctuation)."""
    return all(len(t) <= 4 for t in line.split())
STOP = set("""Esta Para Busque Date Page Como Note Foto Ver Las Los Del Con Sin See The And This These Those For With From New Use Need More Most Some All Any Only Also Every Each Both Other Another Such Same Different Many Much Few Several Enough First Last Next Previous Current Total General Specific Puede Otras Todas Todos Parte Sur Norte Este Oeste Costa Caribe Pacifico Amazonia Colombia Antioquia Boyaca Bucaramanga Santander Caldas Cauca Nari Tolima Huila Meta Cesar Sucre Cordillera Sierra Nevado Parque Reserva Bosque Municipio Departamento Region Provincia Universidad Instituto Fundacion Grupo Proyecto Programa Curso Evento Noticias Contacto Inicio Nosotros Tienda Guia Guias Lista Listado Catalogo Especie Especies Genero Familia Subfamilia Tribu Subtribu Endemica Rango Fotos Autor Fecha Nombre Scientific Report Version Download Available Search Guide Guides Butterfly Butterflies Mariposa Mariposas Polilla Polillas Lepidopteros Lepidoptera Hesperioidea Papilionoidea Rhopalocera Neotropical Neotropic Tropical American North South East West Central Occidente Oriente Bajo Alto Alta Nueva Nuevo Primer Segunda Tercer Cuarto Quinto Sexto Octavo Noveno Decimo Butterflycatalogs""".split())

def caption_names(line):
    """Binomial/trinomial candidates on a line whose remainder is only photo filler."""
    found = []
    for m in CAND.finditer(line):
        if m.group(1) in STOP:
            continue
        found.append(m)
    if not found:
        return []
    remainder = CAND.sub(" ", line)
    if not is_filler(remainder):
        return []
    return [(m.group(1), m.group(2), m.group(3)) for m in found]
HEADER = re.compile(r"^([A-Z][a-z]+idae)\s+de\s+Colombia")
SUB = re.compile(r"(Eudaminae|Pyrrhopyginae|Pyrginae|Heteropterinae|Hesperiinae|Tagiadinae|Papilioninae|Dismorphiinae|Coliadinae|Pierinae|Nemeobiinae|Riodininae|Polyommatinae|Theclinae|Libytheinae|Danainae|Heliconiinae|Limenitidinae|Apaturinae|Biblidinae|Cyrestinae|Nymphalinae|Charaxinae|Satyrinae|Hedylinae)\s+([A-Z][a-z]+(?:ini|inae))?")
LOCALITY = re.compile(r"[A-Z]{2}-")

def main():
    pages = SRC.read_text(encoding="utf-8").split("\f")
    index = defaultdict(lambda: {"paginas": set(), "family": "", "subfamily": "", "tribe": ""})
    fam_pages = defaultdict(set)
    for pi, page in enumerate(pages, 1):
        fam = sub = tribe = ""
        for ln in page.splitlines():
            mh = HEADER.match(ln.strip())
            if mh:
                fam = mh.group(1)
                ms = SUB.search(ln)
                if ms:
                    sub = ms.group(1)
                    tribe = ms.group(2) or ""
                break
        if fam:
            fam_pages[fam].add(pi)
        for ln in page.splitlines():
            for genus, species, subs in caption_names(ln):
                name = f"{genus} {species}" + (f" {subs}" if subs else "")
                rec = index[name]
                rec["paginas"].add(pi)
                rec["family"], rec["subfamily"], rec["tribe"] = fam, sub, tribe

    # cross-reference with checklist (especies by binomial, subespecies by trinomial)
    cl = list(csv.DictReader((ROOT / "agente-datos/data/checklist_2021.csv").open(encoding="utf-8")))
    cl_species, cl_subs = {}, {}
    for r in cl:
        toks = r["taxon_autor_anio"].split()
        if r["seccion"] == "especies":
            cl_species[" ".join(toks[:2])] = r["numero"]
        elif r["seccion"] == "subespecies":
            cl_subs[" ".join(toks[:3])] = r["numero"]
    cl_lookup = dict(cl_species)
    cl_lookup.update({k: v for k, v in cl_subs.items()})
    cl_ep = {}
    for r in cl:
        if r["seccion"] != "especies":
            continue
        toks = r["taxon_autor_anio"].split()
        if len(toks) >= 2:
            cl_ep.setdefault(toks[1], []).append(r["numero"])
    rows = []
    for name, rec in sorted(index.items()):
        toks = name.split()
        n_simple = " ".join(toks[:2])
        num, nivel = "", "sin_match"
        binom_num = cl_species.get(n_simple, "")
        if len(toks) == 3 and name in cl_subs:
            num, nivel = (binom_num or cl_subs[name]), "subespecie"
        elif binom_num:
            num, nivel = binom_num, "especie"
        epiteto = ""
        if not num and len(toks) == 2:
            cands = cl_ep.get(toks[1], [])
            if cands:
                epiteto = ";".join(cands[:3])
                nivel = "revisar_nomenclatura"
        rows.append({
            "taxon": name,
            "family": rec["family"], "subfamily": rec["subfamily"], "tribe": rec["tribe"],
            "paginas": ";".join(str(p) for p in sorted(rec["paginas"])),
            "n_paginas": len(rec["paginas"]),
            "checklist_numero": num,
            "nivel": nivel,
            "epiteto_candidato_checklist": epiteto,
        })
    with (OUT / "fotoguia_indice.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["taxon", "family", "subfamily", "tribe", "paginas", "n_paginas", "checklist_numero", "nivel", "epiteto_candidato_checklist"])
        w.writeheader()
        w.writerows(rows)

    sp_covered = {r["checklist_numero"] for r in rows if r["nivel"] == "especie"}
    sb_covered = {r["checklist_numero"] for r in rows if r["nivel"] == "subespecie"}
    review = [r for r in rows if r["nivel"] == "revisar_nomenclatura"]
    unknown = [r for r in rows if r["nivel"] == "sin_match"]
    report = {
        "paginas_guia": len([p for p in pages if p.strip()]),
        "taxones_en_guia": len(rows),
        "match_exacto_especie": len(sp_covered),
        "match_exacto_subespecie": len(sb_covered),
        "cobertura_especies": f"{len(sp_covered)}/{len(cl_species)} ({round(100*len(sp_covered)/len(cl_species),1)}%)",
        "cobertura_subespecies": f"{len(sb_covered)}/{len(cl_subs)} ({round(100*len(sb_covered)/len(cl_subs),1)}%)",
        "revisar_nomenclatura_mismo_epiteto": len(review),
        "sin_match": len(unknown),
        "por_familia_paginas": {k: len(v) for k, v in sorted(fam_pages.items(), key=lambda kv: -len(kv[1]))},
    }
    print(json.dumps(report, ensure_ascii=False, indent=1))
    (OUT / "fotoguia_reporte.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print("muestra sin match:", [r["taxon"] for r in unknown[:10]])
    print("muestra revisar nomenclatura:", [(r["taxon"], r["epiteto_candidato_checklist"]) for r in review[:5]])

if __name__ == "__main__":
    main()