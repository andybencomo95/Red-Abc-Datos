#!/usr/bin/env python3
"""Build the citation-ready corpus (P3 data layer): chunked sources, every chunk carries its citation.

No architecture is chosen here (vector store/embeddings are deferred to engineering); this emits
the chunk stream any retrieval implementation consumes, with provenance on every chunk.
"""
import json, re, hashlib
from pathlib import Path

ROOT = Path("/home/andypc/Desktop/Carpetas/Proyecto Agente IA Mariposas")
OUT = ROOT / "agente-datos/rag"
CHUNK = 1200
OVERLAP = 150

def chunk_text(text, source, kind, title, cita):
    """Fixed-size character chunks with character overlap; deterministic and inspectable."""
    out, cid = [], 0
    start = 0
    while start < len(text):
        seg = text[start:start + CHUNK]
        if len(seg) > 80 or not out:
            body = seg.strip()
            if body:
                key = hashlib.md5((source + "|" + title + "|" + body[:200]).encode()).hexdigest()[:10]
                out.append({
                    "id": f"{kind}-{key}-{cid}",
                    "fuente": source, "tipo": kind, "titulo": title, "cita": cita,
                    "texto": body,
                })
                cid += 1
        if start + CHUNK >= len(text):
            break
        start += CHUNK - OVERLAP
    return out

def md_front_matter(text):
    meta = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end > 0:
            for ln in text[3:end].splitlines():
                if ":" in ln:
                    k, v = ln.split(":", 1)
                    meta[k.strip()] = v.strip().strip("'\"")
            text = text[end + 4:]
    return meta, text.strip()

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    chunks = []

    # 1) RedABC site pages (harvested markdown)
    pages_dir = ROOT / "WebCloandaRedABC-COLOMBIA/data/markdown/pages"
    for f in sorted(pages_dir.glob("*.md")):
        meta, body = md_front_matter(f.read_text(encoding="utf-8"))
        src = meta.get("source", "")
        title = meta.get("title", f.stem)
        cita = f"RedABC, '{title}', {src} (capturado 30-nov-2026)"
        chunks += chunk_text(body, str(f.relative_to(ROOT)), "pagina_redabc", title, cita)

    # 2) repo knowledge docs
    for f in sorted((ROOT / "WebCloandaRedABC-COLOMBIA/docs").glob("*.md")):
        chunks += chunk_text(f.read_text(encoding="utf-8"), str(f.relative_to(ROOT)), "doc_repo",
                             f.stem, f"WebCloandaRedABC-COLOMBIA/{f.name}")

    # 3) checklist narrative text (per PDF page, not the species table)
    cl = (ROOT / "agente-datos/raw/checklist_2021.txt").read_text(encoding="utf-8").split("\f")
    for pi, page in enumerate(cl, 1):
        body = "\n".join(l for l in page.splitlines() if l.strip())
        if not re.search(r"\d{3,4}\s{2,}\S", body) and len(body) > 200:
            chunks += chunk_text(body, "agente-datos/raw/checklist_2021.txt", "checklist",
                                 f"Lista de chequeo 2021, p. {pi}",
                                 "Garwood, Huertas, Ríos-Málaver & Jaramillo (2021), Mariposas de Colombia: Lista de chequeo")

    # 4) extraction notes (derived metadata, marked as such)
    for f in sorted((ROOT / "agente-datos/notas").glob("*.md")):
        chunks += chunk_text(f.read_text(encoding="utf-8"), str(f.relative_to(ROOT)), "nota_extraccion",
                             f.stem, f"nota de extracción del proyecto: {f.name}")

    with (OUT / "corpus.jsonl").open("w", encoding="utf-8") as fh:
        for c in chunks:
            fh.write(json.dumps(c, ensure_ascii=False) + "\n")
    kinds = {}
    for c in chunks:
        kinds[c["tipo"]] = kinds.get(c["tipo"], 0) + 1
    report = {"chunks": len(chunks), "por_tipo": kinds, "bytes": (OUT / "corpus.jsonl").stat().st_size}
    (OUT / "corpus_reporte.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))
    # every chunk must carry provenance
    missing = [c["id"] for c in chunks if not (c["fuente"] and c["cita"])]
    print("chunks sin cita:", len(missing))

if __name__ == "__main__":
    main()