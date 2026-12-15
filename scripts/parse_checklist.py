#!/usr/bin/env python3
"""Parse 'Lista de Chequeo de Mariposas de Colombia' (2021) pdftotext -layout output.

Emits per-section CSV/JSON plus the family summary table (Tabla 2).
No external data; every value comes from the source text; unknowns stay empty.
"""
import csv, json, re, sys, hashlib
from pathlib import Path

ROOT = Path("/home/andypc/Desktop/Carpetas/Proyecto Agente IA Mariposas")
SRC = ROOT / "agente-datos/raw/checklist_2021.txt"
OUT = ROOT / "agente-datos/data"
PDF = ROOT / "Contexto/1. Catalogos Nacional/1. Lista de Chequeo de Mariposas de Colombia.pdf"

SECTIONS = [
    ("especies", "Subespecies en Colombia", None),          # main list = from first numbered page until this intro
    ("subespecies", "Subespecies de mariposas en Colombia", "Mariposas endémicas de Colombia"),
    ("endemicas", "Mariposas endémicas de Colombia", None),
    ("posibles", "Especies y subespecies posibles de mariposas en Colombia", None),
]

ROW = re.compile(r"^\s{0,8}(\d{1,4})\s{2,}(\S.*)$")
FAMILY = re.compile(r"^\s{0,6}([A-Z][a-z]+idae)\s*$")
TAXLEVEL = re.compile(r"^\s{0,10}(Subfamilia|Tribu|Subtribu)\s*-\s*\S+")
SUBFAM = re.compile(r"^\s{0,10}Subfamilia\s*-\s*Subfamily\s*$")
TRIBE = re.compile(r"^\s{0,10}Tribu\s*-\s*Tribe\s*$")
SUBTRIBE = re.compile(r"^\s{0,10}Subtribu\s*-\s*Subtribe\s*$")

def find_header_positions(lines):
    """Locate column x-positions from a page header line."""
    pos = {}
    for ln in lines:
        if "Especie, autor" in ln or "Subespecie, autor" in ln or "Taxon, autor" in ln:
            pos["taxon"] = ln.index("Especie") if "Especie" in ln else (ln.index("Subespecie") if "Subespecie" in ln else ln.index("Taxon"))
            pos["prev"] = ln.index("Género anterior") if "Género anterior" in ln else None
            pos["endemica"] = ln.index("Endémica") if "Endémica" in ln else None
            pos["foto"] = ln.index("Foto") if "Foto" in ln else None
            pos["range"] = ln.index("Rango") if "Rango" in ln else None
            return pos
    return None

def split_parts(body, base_x):
    """Split a row body on 2+ space gaps; return [(x, text), ...]."""
    parts, i = [], 0
    for m in re.finditer(r"\S(?:.*?\S)?(?=\s{2,}|$)", body):
        parts.append((base_x + m.start(), m.group(0)))
    return parts

RANGEISH = re.compile(r"[A-Z]{2,}([-?,(]|$)|[A-Z]{2,}[A-Z0-9?,\-]*[-?][A-Z0-9?,\-]*|^\d")
CAMEL = re.compile(r"^[A-Z][a-z]+$")

def slice_row(line, pos):
    """Split a data row into fields by 2+ space gaps and part shape (no column guessing)."""
    body = line[pos["taxon"]:] if pos.get("taxon") is not None else line
    parts = split_parts(body, pos.get("taxon") or 0)
    if not parts:
        return "", "", "", "", ""
    taxon = parts[0][1].strip(" .")
    endemica, prev, rango, overflow = "", "", "", []
    flag_idx = next((i for i, (x, t) in enumerate(parts) if i >= 1 and re.match(r"^[Ee](\s|$)", t)), None)
    if flag_idx is not None:
        endemica = parts[flag_idx][1][0]
        if flag_idx > 1 and CAMEL.match(parts[1][1]):
            prev = parts[1][1]
        rest = parts[flag_idx:]
        rest[0] = (rest[0][0], rest[0][1][1:].strip())
        rango = " ".join(t for x, t in rest if t)
    else:
        rest = parts[1:]
        if rest and CAMEL.match(rest[0][1]) and len(rest) > 1:
            prev = rest[0][1]
            rest = rest[1:]
        rango = " ".join(t for x, t in rest)
    # wrapped range overflow: trailing fragments past a 3+ space gap handled by parts;
    # fragments that are 1-3 chars and separated are kept aside, never joined by guessing
    toks = rango.split(" ")
    while len(toks) > 1 and len(toks[-1]) <= 3 and not RANGEISH.match(toks[-1]):
        overflow.insert(0, toks.pop())
    return taxon, prev, endemica, " ".join(toks), " ".join(overflow)

def main():
    text = SRC.read_text(encoding="utf-8")
    pages = text.split("\f")
    # --- locate section boundaries
    starts, intro_page = {}, None
    for i, p in enumerate(pages, 1):
        for key, marker, _ in SECTIONS:
            if marker in p and key not in starts:
                starts[key] = i
        if "Subespecies en Colombia" in p:
            intro_page = i
    # main species list: first page (after the summary) whose numbered row 1 is followed by a taxon
    main_start = None
    for i in range(14, starts["subespecies"]):
        for ln in pages[i - 1].splitlines():
            m = ROW.match(ln)
            if m and m.group(1) == "1" and " " in ln[m.end(1):] and re.search(r"[a-z]{3,}", ln[m.end(1):]):
                main_start = i
                break
        if main_start:
            break
    bounds = {}
    bounds["especies"] = (main_start, intro_page - 1)
    bounds["subespecies"] = (starts["subespecies"], starts["endemicas"] - 1)
    bounds["endemicas"] = (starts["endemicas"], starts["posibles"] - 1)
    bounds["posibles"] = (starts["posibles"], len(pages))

    rows, fam_state = [], {}
    for sec, (p0, p1) in bounds.items():
        for pi in range(p0, p1 + 1):
            page = pages[pi - 1]
            lines = page.splitlines()
            pos = find_header_positions(lines)
            if pos:
                pos.setdefault("prev", None)
            # family/subfamily/tribe tracking (families end in -idae; -inae/-ini never set family)
            def next_token(j):
                for k in range(j + 1, min(j + 4, len(lines))):
                    if lines[k].strip():
                        tok = lines[k].strip().split()[0]
                        return "" if tok.startswith("Sin ") else tok
                return ""
            for j, ln in enumerate(lines):
                mf = FAMILY.match(ln)
                mt = TAXLEVEL.match(ln)
                if mf:
                    fam_state["family"] = mf.group(1)
                    fam_state["subfamily"] = fam_state["tribe"] = fam_state["subtribe"] = ""
                elif mt:
                    level = mt.group(1)
                    key = {"Subfamilia": "subfamily", "Tribu": "tribe", "Subtribu": "subtribe"}[level]
                    fam_state[key] = next_token(j)
                    if key == "subfamily":
                        fam_state["tribe"] = fam_state["subtribe"] = ""
                    elif key == "tribe":
                        fam_state["subtribe"] = ""
                rm = ROW.match(ln)
                if rm and pos:
                    taxon, prev, endemica, rango, overflow = slice_row(ln, pos)
                    if not taxon or taxon.startswith(("Especie", "Subespecie", "Taxon")):
                        continue
                    if endemica not in ("", "E", "e"):
                        endemica = endemica[:1] if endemica[:1] in ("E", "e") else ""
                    rows.append({
                        "seccion": sec, "numero": int(rm.group(1)),
                        "taxon_autor_anio": taxon,
                        "genero_anterior": prev,
                        "endemica": endemica,
                        "rango": rango,
                        "rango_desbordado": overflow,
                        "family": fam_state.get("family", ""),
                        "subfamily": fam_state.get("subfamily", ""),
                        "tribe": fam_state.get("tribe", ""),
                        "subtribe": fam_state.get("subtribe", ""),
                        "pagina_pdf": pi,
                    })

    # --- family summary table (Tabla 2), two columns per line
    fam_rows = []
    tbl_start = None
    for i, p in enumerate(pages, 1):
        if "Familia - Subfamilia" in p and "Géneros" in p:
            tbl_start = i
            break
    if tbl_start:
        cur = {}
        for ln in pages[tbl_start - 1].splitlines() + pages[tbl_start].splitlines():
            if "Genera and species" in ln or "Family - Subfamily" in ln:
                continue
            left, right = ln[:58], ln[58:]
            for half in (left, right):
                m = re.match(r"^\s{0,8}([A-Z][a-z]+(?:idae|inae))\s+(\d+)\s+([\d.]+)\s*$", half)
                if m:
                    name, gen, sp = m.group(1), int(m.group(2)), int(m.group(3).replace(".", ""))
                    if name.endswith("idae"):
                        cur = {"family": name, "subfamily": "", "generos": gen, "especies": sp}
                        fam_rows.append(cur)
                    elif cur and name.endswith("inae") and not fam_rows[-1].get("subfamily_locked"):
                        fam_rows.append({"family": cur["family"], "subfamily": name, "generos": gen, "especies": sp})

    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["seccion", "numero", "taxon_autor_anio", "genero_anterior", "endemica", "rango", "rango_desbordado", "family", "subfamily", "tribe", "subtribe", "pagina_pdf"]
    with (OUT / "checklist_2021.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    with (OUT / "checklist_familias_tabla2.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["family", "subfamily", "generos", "especies"])
        w.writeheader()
        w.writerows(fam_rows)

    # --- validations
    report = {"secciones": {}, "bounds": {k: list(v) for k, v in bounds.items()}}
    for sec, _m, _e in SECTIONS:
        rs = [r for r in rows if r["seccion"] == sec]
        nums = [r["numero"] for r in rs]
        report["secciones"][sec] = {
            "filas": len(rs), "numero_maximo": max(nums) if nums else None,
            "huecos": sorted(set(range(1, (max(nums) if nums else 0) + 1)) - set(nums))[:20],
        }
    endemic_main = sum(1 for r in rows if r["seccion"] == "especies" and r["endemica"] in ("E", "e"))
    report["endemicas_en_lista_principal"] = endemic_main
    report["filas_endemicas_anexo"] = report["secciones"]["endemicas"]["filas"]
    ranges = {}
    for r in rows:
        if r["rango"]:
            for code in re.split(r"[,\s]+", r["rango"]):
                if code:
                    ranges[code] = ranges.get(code, 0) + 1
    report["codigos_rango_distintos"] = len(ranges)
    report["codigos_rango_top"] = sorted(ranges.items(), key=lambda kv: -kv[1])[:12]
    report["rango_desbordado_no_vacio"] = sum(1 for r in rows if r["rango_desbordado"])
    report["genero_anterior_no_vacio"] = sum(1 for r in rows if r["genero_anterior"])
    report["familia_vacia_especies"] = sum(1 for r in rows if r["seccion"] == "especies" and not r["family"])
    tot_species = sum(f["especies"] for f in fam_rows if not f["subfamily"])
    tot_genera = sum(f["generos"] for f in fam_rows if not f["subfamily"])
    report["tabla2_total_especies_familias"] = tot_species
    report["tabla2_total_generos_familias"] = tot_genera
    report["tabla2_esperado"] = {"especies": 3642, "generos": 752}
    md5 = hashlib.md5(PDF.read_bytes()).hexdigest()
    manifest = {
        "fuente": str(PDF), "fuente_md5": md5,
        "metodo": "pdftotext -layout -> scripts/parse_checklist.py",
        "secciones": {s: {"paginas": b} for s, b in bounds.items()},
        "conteos": {s: v["filas"] for s, v in report["secciones"].items()},
        "nota": "taxon_autor_anio conserva el texto impreso; familia procede de las cabeceras del PDF; Rangos y Endémica según columnas; posibles/especies posibles incluidas aparte.",
    }
    (OUT / "checklist_2021.json").write_text(json.dumps({"manifest": manifest, "filas": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()