#!/usr/bin/env python3
"""T11: regional department evidence from GBIF Colombian occurrence records (S6 provenance).

Source: GBIF public API (https://api.gbif.org/v1). Two steps per checklist binomial:

1. `species/match` resolves the name; only EXACT SPECIES matches whose canonical name
   equals the checklist binomial are kept (a genus fallback or fuzzy match is rejected).
2. `occurrence/search?speciesKey=<accepted species key>&country=CO&facet=stateProvince`
   returns the number of Colombian occurrences per state/province name.

The raw per-species answers are stored verbatim in `raw/gbif_regional/especies.jsonl`
(with query date, GBIF keys and URLs) so the build is reproducible offline. The build
maps only recognized Colombian departments (including GBIF spelling variants such as
`Boyaca`, `Chocó Department` or `Bogota, District Capital`), rejects unknown/foreign
province names instead of guessing, and writes `data/regionales_gbif.csv`:

    taxon,region,registros,fuente,archivo

This is occurrence evidence, not a taxonomic change: checklist membership and the
existing regional CSV (legacy + national guides) are untouched.

Usage:
    python3 scripts/importar_gbif_regional.py --fetch [--threads 4]
    python3 scripts/importar_gbif_regional.py --build
"""
import argparse
import concurrent.futures
import csv
import datetime as dt
import json
import re
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

try:  # keep-alive HTTP sessions make the GBIF fetch ~10x faster than one TLS per call
    import requests
except ImportError:  # pragma: no cover - fallback for minimal environments
    requests = None

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
RAW_DIR = BASE / "raw" / "gbif_regional"
RAW_JSONL = RAW_DIR / "especies.jsonl"
RESUMEN_FETCH = RAW_DIR / "resumen_fetch.json"
RESUMEN_BUILD = RAW_DIR / "resumen_build.json"
CHECKLIST = DATA / "checklist_2021.csv"
OUT_CSV = DATA / "regionales_gbif.csv"
API = "https://api.gbif.org/v1"
USER_AGENT = "agente-mariposas/1.0 (local research; GBIF regional facet import)"

DEPARTAMENTOS = [
    "Amazonas", "Antioquia", "Arauca", "Atlántico", "Bolívar", "Boyacá", "Caldas",
    "Caquetá", "Casanare", "Cauca", "Cesar", "Chocó", "Córdoba", "Cundinamarca",
    "Guainía", "Guaviare", "Huila", "La Guajira", "Magdalena", "Meta", "Nariño",
    "Norte de Santander", "Putumayo", "Quindío", "Risaralda", "Santander", "Sucre",
    "Tolima", "Valle del Cauca", "Vaupés", "Vichada", "Bogotá",
    "San Andrés y Providencia",
]


def norm(texto):
    s = unicodedata.normalize("NFD", str(texto or "").lower())
    return " ".join("".join(c for c in s if unicodedata.category(c) != "Mn").split())


CANON_DEP = {norm(d): d for d in DEPARTAMENTOS}
ALIAS_GBIF = {
    "bogota, district capital": "Bogotá",
    "bogota district capital": "Bogotá",
    "bogota capital district": "Bogotá",
    "bogota, capital district": "Bogotá",
    "bogota d.c.": "Bogotá",
    "bogota, d.c.": "Bogotá",
    "bogota dc": "Bogotá",
    "bogota d c": "Bogotá",
    "distrito capital": "Bogotá",
    "distrito capital de bogota": "Bogotá",
    "santiago de cali": "Valle del Cauca",
    "cali": "Valle del Cauca",
    "valle de cauca": "Valle del Cauca",
    "villavicencio": "Meta",
    "san andres y providencia": "San Andrés y Providencia",
    "archipielago de san andres, providencia y santa catalina": "San Andrés y Providencia",
    "archipielago de san andres providencia y santa catalina": "San Andrés y Providencia",
    "san andres, providencia y santa catalina": "San Andrés y Providencia",
}


def departamento_gbif(nombre):
    """GBIF stateProvince string -> canonical Colombian department, or None (no guessing)."""
    if nombre is None:
        return None
    t = norm(nombre)
    if not t:
        return None
    if t in CANON_DEP:
        return CANON_DEP[t]
    if t in ALIAS_GBIF:
        return ALIAS_GBIF[t]
    t2 = re.sub(r"\s+(department|departamento|province|provincia)$", "", t).strip()
    if t2 in CANON_DEP:
        return CANON_DEP[t2]
    if t2 in ALIAS_GBIF:
        return ALIAS_GBIF[t2]
    return None


def match_valido(nombre, match):
    """Only an EXACT SPECIES match with the same binomial as the checklist name."""
    if not match or not isinstance(match, dict):
        return False
    if match.get("matchType") != "EXACT":
        return False
    if match.get("rank") != "SPECIES":
        return False
    if not match.get("speciesKey"):
        return False
    canon = match.get("canonicalName") or ""
    if len(canon.split()) < 2 or len(nombre.split()) < 2:
        return False
    return norm(" ".join(canon.split()[:2])) == norm(" ".join(nombre.split()[:2]))


def nombres_checklist():
    """Unique checklist binomials (normalized key -> checklist display name)."""
    salida = {}
    if not CHECKLIST.exists():
        return salida
    with CHECKLIST.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("seccion") not in ("especies", "subespecies"):
                continue
            toks = (row.get("taxon_autor_anio") or "").split()
            if len(toks) < 2:
                continue
            nombre = " ".join(toks[:2])
            clave = norm(nombre)
            if clave not in salida:
                salida[clave] = nombre
    return dict(sorted(salida.items()))


_SESION_LOCAL = threading.local()


def _sesion():
    if requests is None:
        return None
    s = getattr(_SESION_LOCAL, "s", None)
    if s is None:
        s = requests.Session()
        s.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})
        _SESION_LOCAL.s = s
    return s


def _esperar_reintento(exc, intento):
    """Back off longer on GBIF 429 rate limiting; honor Retry-After when present."""
    espera = 1.5 * (intento + 1)
    resp = getattr(exc, "response", None)
    status = getattr(resp, "status_code", None)
    if status == 429:
        try:
            espera = max(espera, float(resp.headers.get("Retry-After") or 0))
        except (TypeError, ValueError):
            pass
        espera = max(espera, 5.0 * (intento + 1))
    time.sleep(espera)


def _get_json(url, timeout=30, intentos=3):
    ultimo = None
    sesion = _sesion()
    for intento in range(intentos):
        try:
            if sesion is not None:
                r = sesion.get(url, timeout=(10, timeout))
                r.raise_for_status()
                return r.json()
            req = urllib.request.Request(
                url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001 - retry network failures then record
            ultimo = exc
            if intento + 1 < intentos:
                _esperar_reintento(exc, intento)
    raise ultimo


def _consultar_especie(nombre, consultado, timeout=30, intentos=3):
    try:
        match_url = API + "/species/match?name=" + urllib.parse.quote(nombre)
        m = _get_json(match_url, timeout=timeout, intentos=intentos)
        match = {k: m.get(k) for k in (
            "usageKey", "acceptedUsageKey", "speciesKey", "scientificName",
            "canonicalName", "rank", "status", "confidence", "matchType")}
        rec = {
            "taxon": nombre,
            "consultado": consultado,
            "match_url": match_url,
            "match": match,
            "match_estricto": match_valido(nombre, match),
        }
        if rec["match_estricto"]:
            key = match["speciesKey"]
            url = API + "/occurrence/search?" + urllib.parse.urlencode({
                "speciesKey": key, "country": "CO", "facet": "stateProvince",
                "facetLimit": "100", "limit": "0",
            })
            d = _get_json(url, timeout=timeout, intentos=intentos)
            facet = []
            for fa in d.get("facets", []):
                if fa.get("field") == "STATE_PROVINCE":
                    facet = [{"name": it.get("name"), "count": int(it.get("count") or 0)}
                             for it in fa.get("counts", [])]
            rec["ocurrencia"] = {
                "url": url,
                "count": int(d.get("count") or 0),
                "state_province": facet,
            }
        else:
            rec["ocurrencia"] = None
        return rec
    except Exception as exc:  # noqa: BLE001 - keep error record for later retry
        return {"taxon": nombre, "consultado": consultado, "error": repr(exc)}


def _leer_raw():
    registros = []
    if not RAW_JSONL.exists():
        return registros
    with RAW_JSONL.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                registros.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return registros


def _dedupe_registros(registros):
    """One record per normalized binomial; a success record wins over an error record."""
    por_clave = {}
    for rec in registros:
        nombre = rec.get("taxon") or ""
        clave = norm(" ".join(nombre.split()[:2]))
        if not clave:
            continue
        previo = por_clave.get(clave)
        if previo is None or ("error" in previo and "error" not in rec):
            por_clave[clave] = rec
    return [por_clave[k] for k in sorted(por_clave)]


def _escribir_raw(registros):
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    tmp = RAW_JSONL.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        for rec in registros:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    tmp.replace(RAW_JSONL)


def fetch(threads=4, timeout=30, intentos=3):
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    consultado = dt.date.today().isoformat()
    nombres = nombres_checklist()
    existentes = _dedupe_registros(_leer_raw())
    hechos = {norm(r.get("taxon", "")) for r in existentes if "error" not in r}
    pendientes = [n for k, n in nombres.items() if k not in hechos]
    print(f"checklist={len(nombres)} ya_ok={len(hechos)} pendientes={len(pendientes)}",
          flush=True)

    # Rewrite the file with existing success/error records, appending new answers.
    resultados = list(existentes)
    nuevas = []
    with RAW_JSONL.open("a", encoding="utf-8") as fh:
        if existentes and not RAW_JSONL.read_text(encoding="utf-8").endswith("\n"):
            fh.write("\n")
        done = 0
        t0 = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=threads) as ex:
            futuros = {ex.submit(_consultar_especie, n, consultado, timeout, intentos): n
                       for n in pendientes}
            for fut in concurrent.futures.as_completed(futuros):
                rec = fut.result()
                nuevas.append(rec)
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fh.flush()
                done += 1
                if done % 100 == 0 or done == len(pendientes):
                    print(f"  {done}/{len(pendientes)} en {time.time() - t0:.1f}s",
                          flush=True)
    resultados += nuevas
    resultados = _dedupe_registros(resultados)
    _escribir_raw(resultados)
    ok = [r for r in resultados if "error" not in r]
    errores = [r for r in resultados if "error" in r]
    estrictos = [r for r in ok if r.get("match_estricto")]
    con_co = [r for r in estrictos if (r.get("ocurrencia") or {}).get("state_province")]
    resumen = {
        "consultado": consultado,
        "fuente": "GBIF.org occurrence API (species/match + occurrence/search country=CO facet=stateProvince)",
        "api": API,
        "checklist_binomiales": len(nombres),
        "consultados": len(resultados),
        "ok": len(ok),
        "errores": len(errores),
        "match_estricto": len(estrictos),
        "con_registros_co": len(con_co),
        "errores_muestra": [r for r in errores[:10]],
    }
    RESUMEN_FETCH.write_text(json.dumps(resumen, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2), flush=True)
    return resumen


def construir_filas(registros):
    """Raw GBIF records -> unique (taxon, department) rows with summed occurrence counts."""
    acumulado = defaultdict(int)
    taxon_por_clave = {}
    fuente_por_clave = {}
    for rec in registros:
        if not isinstance(rec, dict) or "error" in rec:
            continue
        nombre = rec.get("taxon") or ""
        match = rec.get("match") or {}
        if not match_valido(nombre, match):
            continue
        clave = norm(" ".join(nombre.split()[:2]))
        taxon_por_clave.setdefault(clave, nombre)
        ocurrencia = rec.get("ocurrencia") or {}
        key = match.get("speciesKey")
        consultado = rec.get("consultado") or ""
        fuente_por_clave.setdefault(
            clave,
            f"GBIF.org occurrence API (consultado {consultado}; speciesKey={key}; "
            f"country=CO; facet=stateProvince)")
        for item in ocurrencia.get("state_province") or []:
            depto = departamento_gbif(item.get("name"))
            if not depto:
                continue
            conteo = int(item.get("count") or 0)
            if conteo <= 0:
                continue
            acumulado[(clave, depto)] += conteo
    filas = []
    for (clave, depto), conteo in sorted(acumulado.items()):
        filas.append({
            "taxon": taxon_por_clave.get(clave, clave),
            "region": depto,
            "registros": conteo,
            "fuente": fuente_por_clave.get(clave, "GBIF.org occurrence API"),
            "archivo": "raw/gbif_regional/especies.jsonl",
        })
    filas.sort(key=lambda r: (norm(r["taxon"]), r["region"]))
    return filas


def build():
    consultado = dt.date.today().isoformat()
    registros = _dedupe_registros(_leer_raw())
    filas = construir_filas(registros)
    DATA.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["taxon", "region", "registros", "fuente", "archivo"])
        w.writeheader()
        w.writerows(filas)

    desconocidas = Counter()
    for rec in registros:
        if "error" in rec or not rec.get("match_estricto"):
            continue
        for item in (rec.get("ocurrencia") or {}).get("state_province") or []:
            if departamento_gbif(item.get("name")) is None:
                desconocidas[str(item.get("name"))] += int(item.get("count") or 0)
    resumen = {
        "consultado": consultado,
        "registros_raw": len(registros),
        "filas": len(filas),
        "taxones": len({norm(r["taxon"]) for r in filas}),
        "departamentos": sorted({r["region"] for r in filas}),
        "provincias_desconocidas": [
            {"nombre": n, "registros": c} for n, c in desconocidas.most_common(50)],
    }
    RESUMEN_BUILD.write_text(json.dumps(resumen, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2), flush=True)
    return resumen


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fetch", action="store_true", help="fetch raw GBIF facets")
    ap.add_argument("--build", action="store_true", help="build data/regionales_gbif.csv")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=30)
    ap.add_argument("--intentos", type=int, default=3)
    args = ap.parse_args()
    if not args.fetch and not args.build:
        ap.error("indica --fetch y/o --build")
    if args.fetch:
        fetch(threads=args.threads, timeout=args.timeout, intentos=args.intentos)
    if args.build:
        build()


if __name__ == "__main__":
    main()
