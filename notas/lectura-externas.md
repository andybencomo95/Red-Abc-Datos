# Lectura — fotos externas (iNaturalist) para entrenamiento (ronda 4)

- Fuente autorizada por el usuario (2026-12): fotos externas para ENTRENAR el modelo de
  visión; las respuestas del agente siguen citando solo `agente-datos` (S6).
- Script: `Projecto-AGENTE-IA-REDABC/scripts/ingestar_fotos_externas.py` (polite API:
  pausas, reintento, tope de tiempo). Salida: `agente-datos/imagenes/externas/` +
  `manifiesto_externas.csv` (taxon, ruta, url, licencia, id_observacion, fuente).

## Piloto (60 especies, 7m40s)

- Checklist 3.642 especies; **1.068 sin cobertura** del índice de tiles (no ~880 como se
  estimó).
- Resultado: **29/60 con fotos, 128 fotos** (cc-by-nc 103, cc-by 23, cc0 2). Sin ND,
  sin archivos rotos, verificación de manifiesto OK.
- Control visual de 2 especies (Abananote hylonome, Agraulis vanillae): adultos bien
  identificados, encuadres de teléfono reales — bueno para el caso de uso.
- 31/60 sin foto en Colombia con grade research (muchas son andinas/raras: Abananote,
  Actinote, Adelpha, Altopedaliodes...). Es el patrón esperado: las especies raras
  tendrán pocas fotos públicas; el arranque en frío seguirá existiendo para ellas.
- Trampa de mapeo corregida: especies movidas de género (columna `genero_anterior` del
  checklist) aparecían "sin cobertura" porque sus tiles están bajo el género viejo
  (ej.: Agraulis vanillae con tiles en Dione_vanillae). El script ahora chequea ambos
  géneros y el run completo es reanudable (salta especies ya descargadas).

## Corrida completa (1 h 31 m)

- Reanudada por el usuario y terminada: **1.052 especies intentadas (sin cobertura real tras
  el fix genero_anterior), 385 con fotos, 1.532 fotos** (cc-by-nc 1.249, cc-by 262, cc0 10,
  cc-by-sa 11). Sin ND, sin archivos rotos, manifiesto verificado.
- 668 especies siguen sin foto pública research-grade en Colombia (andinas/raras:
  Abananote, Actinote, Adelpha, Altopedaliodes...): para ellas el arranque en frío sigue
  siendo esperable y el agente debe abstenerse honestamente.
- Cobertura del índice: 3.761 -> **4.145 clases** (3.761 taxones de la guía + 384 especies
  nuevas de externas; 1 fusión real: Apyrrothrix_maculosa -> Melanopyge_maculosa).
  Fotos: 12.228 -> **13.760**. 300 de las 385 especies nuevas tienen >=2 fotos (entran en
  la métrica de despliegue).
- Fusión: copia directa jpg a tiles/ con prefijo `ext_` (sin conversión); entrenar_foto.py
  y exportar_finetuned.py ahora aceptan png/jpg/jpeg. `externas/` queda como archivo de
  origen con su manifiesto (procedencia de licencias).
- Entrenador parametrizado por entorno: EPOCAS (default 8 = receta r2), SUAVIZADO (0),
  COSINE (0). Ronda 5 lanzada con la receta de r2 + datos ampliados; regla de despliegue
  intacta: sólo si supera 35,2% top-1 en despliegue.

## Ronda 6: filtro de autoconsistencia sobre ext_ y reintento (palanca elegida por el usuario)

- Filtro con embeddings de r2 (el modelo en producción), reglas fijas: descarte si
  sim-al-centroide del grupo < mediana−0,15 (75 outliers) o < 0,55 absoluto; tope 3 fotos
  por especie (prioridad: orden top-votos de iNat). Manifiesto completo:
  `externas/filtro_externas.csv` (936 guardadas / 596 descartadas).
- Distribución medida: sim-al-centroide mediana 0,781 (p5 0,616); pares intra-especie
  mediana 0,467. Pendiente no aplicada: deduplicación por sim entre pares (el tope 3 y el
  descarte de outliers la hacen innecesaria para este reintento).
- Validación visual: la peor descartada (Manataria maculata, sim 0,468) es una mancha
  borrosa irreconocible; una guardada límite (Memphis xenocles, sim 0,569) es un espécimen
  de colección identificado con etiquetas — el filtro discrimina bien.
- Conjunto ronda 6: tiles 12.228 (originales) + 936 ext_ = **13.164 fotos / 4.145 clases**.
  Entrenamiento con receta r2 (EPOCAS=8, sin cosine/smoothing); regla de despliegue
  intacta: sólo si supera 35,2% top-1 en el benchmark original de 11.376 consultas.

## Resultado de la ronda 5: NO se despliega — mezcla de dominios empeora

- Despliegue total (12.823 consultas, incluye ext_): 34,6% top-1 / 50,2% top-3.
- **Mismo benchmark de r2 (sólo tiles originales, 11.376 consultas): 31,8% top-1 vs 35,2%
  de r2 (−3,4 pt, ~7 s.d.)** — las fotos de campo enseñaron rasgos que dañan el dominio
  de las fotos de guía.
- Regla aplicada: r2 restaurada (md5 verificado) y sigue en producción; r5 archivada en
  modelos/fine_tuned_r5.{pt,onnx} + fine_tuning_resultado_r5.json. Detalle y opciones para
  la ronda 6 en Projecto-AGENTE-IA-REDABC/odd/notas-foto.md.

## Ocurrencias GBIF.org Colombia para evidencia regional (T11, 2026-12-23)

- Fuente externa autorizada por el usuario: API pública de GBIF (`https://api.gbif.org/v1`).
- Script: `scripts/importar_gbif_regional.py` (`--fetch` reanudable, `--build`). Crudo en
  `raw/gbif_regional/especies.jsonl` + `resumen_fetch.json`/`resumen_build.json` (raw está
  excluido de git; el build es reproducible con el script). Salida versionada:
  `data/regionales_gbif.csv`.
- Por cada binomial del checklist: `species/match` y solo se acepta EXACT de rango
  especie con el mismo binomio; luego `occurrence/search` con `speciesKey` aceptada,
  `country=CO`, `facet=stateProvince`, `facetLimit=100`, `limit=0`.
- Fetch: 3.642 consultadas, 0 errores finales (5 errores 429 se reintentaron), 2.809
  matches estrictos, 2.253 especies con registros en Colombia. Build: 15.909 filas
  taxón-departamento, 2.250 taxones, 33 departamentos.
- Regla de mapeo: solo departamentos colombianos reconocidos, con grafías documentadas de
  GBIF; provincias extranjeras o desconocidas se descartan (no se adivinan). Los nombres
  raros no mapeados quedan listados en `resumen_build.json` para revisión futura.
- Uso: evidencia de presencia regional (filtro por departamento de la clave y pista
  regional de confirmación). Es presencia de ocurrencias, no una confirmación: el
  evaluador muestra que amplía cobertura (66,8% -> 88,0%) pero baja la tasa condicional
  (89,8% -> 84,7% por ensayo); no se usa para cambiar taxonomía, checklist ni conteos.
