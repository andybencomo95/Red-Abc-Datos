# Régimen de re-cosecha y actualización del conocimiento (P6)

Objetivo: que el agente nunca responda con datos viejos, y que cada cambio de conocimiento quede
registrado, verificado y aprobado por una persona (S13).

## 1. Qué se recolecta y con qué

| Dato | Fuente | Herramienta | Dónde queda |
| --- | --- | --- | --- |
| Páginas de RedABC | REST API `https://www.redabc.org/wp-json/wp/v2/pages?per_page=100` | `.venv/bin/python scripts/harvest_redabc.py` (o `--pages`, que es offline y sólo convierte el JSON ya capturado) | `WebCloandaRedABC-COLOMBIA/data/raw/wp-json/pages.json` + `data/markdown/pages/` |
| Productos de la tienda | scraping de `/tiendavirtual/` (Scrapling) | `scripts/harvest_redabc.py --store` | `data/raw/store-products.json` |
| Espejo visual del sitio | `wget --mirror` (ver `web-cloned/README.md`) | manual | `web-cloned/www.redabc.org/` |
| Taxonomía | checklist 2021 + foto-guía 2024 (PDF del corpus) | `agente-datos/scripts/parse_checklist.py`, `parse_fotoguia.py` | `agente-datos/data/` |

Reglas que ya están implementadas en el cosechador: consulta `robots.txt` antes de cada pedido,
1 pedido por segundo, User-Agent de navegador estándar. No cambiarlas sin autorización.

## 2. Cuándo recolectar (disparadores)

1. **Antes de cada despliegue del agente** — siempre. Los datos de RedABC son una foto con fecha;
   el agente cita la fecha de captura.
2. **Cuando la tienda reabra** — hoy dice "Por el momento estamos trabajando en actualizaciones.
   ¡Pronto volveremos!". Al reabrir, `--store` trae el catálogo comercial real.
3. **Cuando las 7 fichas de mariposas dejen de ser placeholders** — revisar si las páginas
   `/mariposa-*/` salieron del estado "Su título va aquí"; el cosechador las saltaba por eso.
4. **Revisión mensual ligera** (5 minutos): comparar el número de páginas de la API con el
   `manifest.json` de la última corrida. Si cambió, recolectar.
5. **Cuando se publique una nueva lista de chequeo de mariposas de Colombia** — la cifra oficial
   puede cambiar (hoy 3.642 especies, 2021). Revisar Humboldt y butterflycatalogs.com.

## 3. Después de recolectar: verificación obligatoria

```bash
# 1) páginas -> markdown
.venv/bin/python scripts/harvest_redabc.py --pages
# 2) tienda (si reabrió)
.venv/bin/python scripts/harvest_redabc.py --store
# 3) reconstruir el corpus del agente y comparar conteos
cd ../.. && python3 agente-datos/scripts/build_rag.py
# 4) revisar que el número de chunks cambió sólo lo esperado (ver corpus_reporte.json)
```

Chequeos: (a) `data/markdown/pages/` mantiene las 18 páginas o documenta cuáles se agregaron;
(b) el `manifest.json` registra la fecha nueva; (c) los placeholders de mariposas siguen
identificados; (d) si la taxonomía cambió, regenerar `checklist_2021.csv` y el índice de fotos.

## 4. Control de versiones del conocimiento (S13)

1. Toda corrida genera una entrada en `agente-datos/raw/manifest_cosechas.md` con: fecha, qué se
  recolectó, conteos, y qué cambió respecto de la corrida anterior.
2. La herramienta de actualización del agente **propone** los cambios (nuevas especies, nombres,
  fichas) con su evidencia; **una persona (curador) aprueba** cada uno.
3. Nada se aplica al corpus original de `Contexto/` — es material de referencia de sólo lectura.
4. El agente cita siempre la fuente y la fecha de captura.

## 5. Fallas y qué hacer

| Señal | Acción |
| --- | --- |
| `robots.txt` cambió o bloquea | detener la cosecha y avisar; nunca bypassear |
| Imunify360 responde con bot-check | esperar y reintentar con el User-Agent estándar, sin técnicas de evasión |
| La API devuelve 404/5xx o cambia el esquema | pausar, reportar el defecto con el detalle del error |
| Productos siguen en 404 | normal mientras la tienda esté en mantenimiento; no insistir |
| Una captcha o bloqueo persistente | parar y derivar a RedABC (canales oficiales, S14) |