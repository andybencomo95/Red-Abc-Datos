#!/usr/bin/env python3
"""Fine join: crop each guide page's 3x4 photo grid and label each tile with its caption species.

Geometry per page (points, from bbox analysis): header ~31-45, photo rows above each caption
number line; a row's photos sit between its number line and the next caption number line.
Columns are three equal slices of the page width.
Output: agente-datos/imagenes/tiles/<taxon>/<page>_<col>_<row>.png + an index CSV.
"""
import csv, re, subprocess, sys
from pathlib import Path
from PIL import Image

ROOT = Path("/home/andypc/Desktop/Carpetas/Proyecto Agente IA Mariposas")
PDF = ROOT / "Contexto/1. Catalogos Nacional/8. COLOMBIA Butterfly Guide Butterflycatalogs 29SEP2024 (1).pdf"
OUT = ROOT / "agente-datos/imagenes/tiles"
IDX = ROOT / "agente-datos/data/fotoguia_imagenes_etiquetadas.csv"
DPI = 150
SCALE = DPI / 72.0
CAND = re.compile(r"\b([A-Z][a-z]{2,})\s+([a-z][a-z-]{2,})(?:\s+([a-z][a-z-]{3,}))?\b")

def page_words(pdf, page):
    html = subprocess.run(["pdftotext", "-bbox", "-f", str(page), "-l", str(page), str(pdf), "-"],
                          capture_output=True, text=True).stdout
    out = []
    for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]+)</word>', html):
        out.append((float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), m.group(5)))
    return out

def rows_of_captions(words):
    """Caption number lines: a horizontal band of 1-3 short pure numbers near the left half."""
    nums = sorted((y0, y1, x0, t) for x0, y0, x1, y1, t in words if re.fullmatch(r"\d{1,4}", t))
    rows, cur = [], []
    for y0, y1, x0, t in nums:
        if cur and y0 - cur[-1][0] > 12:
            rows.append(cur)
            cur = []
        cur.append((y0, y1, x0, t))
    if cur:
        rows.append(cur)
    out = []
    for r in rows:
        if len(r) < 2:
            continue
        ys = [y for y, _, _, _ in r]
        out.append((min(ys), max(y for _, y, _, _ in r), [t for _, _, _, t in sorted(r, key=lambda z: z[2])]))
    return out

def species_for_row(words, y_num, y_next_num, page_h):
    """Species names of the caption block below the number line (first 135 pt)."""
    bottom = min(y_num + 135, y_next_num - 6 if y_next_num else page_h)
    band = [w for w in words if y_num + 8 <= w[1] <= bottom]
    lines = {}
    for w in band:
        lines.setdefault(round(w[1] / 6), []).append(w)
    names = []
    for _, ws in sorted(lines.items()):
        ws = sorted(ws, key=lambda w: w[0])
        text, offsets, pos = "", [], 0
        for w in ws:
            offsets.append((pos, w[0]))
            text += w[4] + " "
            pos += len(w[4]) + 1
        for m in CAND.finditer(text):
            x = next((x for off, x in offsets if off >= m.start()), ws[-1][0])
            names.append((x, ws[0][1], f"{m.group(1)} {m.group(2)}" + (f" {m.group(3)}" if m.group(3) else "")))
    return names

def main():
    pages = [int(p) for p in sys.argv[1:]] if len(sys.argv) > 1 else [1112]
    OUT.mkdir(parents=True, exist_ok=True)
    rows_idx = []
    for page in pages:
        words = page_words(PDF, page)
        if not words:
            continue
        page_w = max(w[2] for w in words)
        page_h = max(w[3] for w in words)
        body = [w for w in words if 50 < w[1] < page_h - 40]
        caps = rows_of_captions(body)
        if not caps:
            print(f"p{page}: sin pies de foto")
            continue
        tmp = Path(f"/tmp/tile_p{page}")
        subprocess.run(["pdftoppm", "-png", "-r", str(DPI), "-f", str(page), "-l", str(page), str(PDF), str(tmp)], check=True)
        rendered = sorted(Path("/tmp").glob(f"tile_p{page}*.png"))[0]
        img = Image.open(rendered)
        for i, (y_num, y_num_end, nums) in enumerate(caps):
            y_next = caps[i + 1][0] if i + 1 < len(caps) else page_h
            names = species_for_row(body, y_num, y_next, page_h)
            for c in range(3):
                x0p, x1p = page_w * c / 3.0, page_w * (c + 1) / 3.0
                y_top = y_num_end + 6
                y_bot = y_num - (y_num - y_next) * 0.0 or y_num
                y_bot = y_num + min(120, (y_next - y_num) * 0.75) if i + 1 < len(caps) else y_num + 120
                box = (int(x0p * SCALE), int(y_top * SCALE), int(x1p * SCALE), int(y_bot * SCALE))
                tile = img.crop(box)
                cands = [n for (x, y, n) in names if x0p <= x < x1p]
                taxon = cands[0] if cands else f"desconocido_{nums[c] if c < len(nums) else c}"
                d = OUT / taxon.replace(" ", "_")
                d.mkdir(parents=True, exist_ok=True)
                fn = d / f"p{page}_c{c+1}_r{i+1}.png"
                tile.save(fn)
                rows_idx.append({"pagina": page, "fila": i + 1, "columna": c + 1, "taxon_pie": taxon,
                                  "numero_foto": nums[c] if c < len(nums) else "", "archivo": str(fn.relative_to(ROOT))})
        rendered.unlink(missing_ok=True)
        print(f"p{page}: {len(caps)} filas x 3 columnas")
    if rows_idx:
        with IDX.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["pagina", "fila", "columna", "taxon_pie", "numero_foto", "archivo"])
            w.writeheader()
            w.writerows(rows_idx)
        print("tiles:", len(rows_idx), "| taxones distintos:", len({r["taxon_pie"] for r in rows_idx}))

if __name__ == "__main__":
    main()