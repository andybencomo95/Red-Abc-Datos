# Notas de lectura — foto-guía 2024 (P2)

## Hallazgo principal: no requiere OCR

`8. COLOMBIA Butterfly Guide Butterflycatalogs 29SEP2024 (1).pdf` (1.247 pp., Garwood &
Jaramillo 2024, ed. COP16) **tiene capa de texto**: los nombres de especie, localidad, fecha,
altitud, fotógrafo y código de rango son texto extraíble. El muestreo inicial que sugería "sin
capa de texto" sólo había mirado las pp. 1-2 (imágenes). `pdftotext -layout` extrae todo en ~2 s.

## Estructura

- Retícula 3×3 por página: cada foto lleva número de foto de la guía, nombre (a veces trinomial
  de subespecie), a veces `was <género>` (nombre anterior), localidad tipo `CO-RAA, 1700m Oct08`,
  código de rango e iniciales del fotógrafo (`DvG`, `BB`, `KG`, `FM`…).
- Encabezado de página: `<Familia> de Colombia` + subfamilia + tribu; pie: `pág. N de M`.
- Páginas con texto: 1.243 de 1.247.

## Salidas

- `data/fotoguia_indice.csv` — 3.899 taxones → páginas donde aparecen, con familia/subfamilia/
  tribu, `checklist_numero` cuando coincide, `nivel` (especie/subespecie/revisar_nomenclatura/
  sin_match) y `epiteto_candidato_checklist` para los casos de deriva.
- `data/fotoguia_reporte.json` — conteos.

## Cobertura verificada

- **2.647 de 3.642 especies (72,7%)** tienen al menos una foto (directa o vía subespecie).
- 813 subespecies (39,0%) con foto directa.
- Páginas por familia: Nymphalidae 403, Hesperiidae 324, Riodinidae 219, Lycaenidae 107,
  Pieridae 53, Papilionidae 33, Hedylidae 8.

## Deriva nomenclatural (importante para el agente)

La guía (sep-2024) usa **nomenclatura más nueva que el checklist (2021)**, de los mismos autores.
Evidencia: guía `Abaeis arbela` = checklist #1221 `Eurema arbela`; guía `Abaeis brephos` =
#1229 `Leucidia brephos`; guía `Actinote abana` = checklist #2720 `Abananote abana`; guía
`Actinote alcione` ↔ checklist `Altinote alcione`. 268 taxones quedaron marcados
`revisar_nomenclatura` (mismo epíteto, otro género) y 370 `sin_match` (en su mayoría trinomiales
de géneros que cambiaron de nombre). **Regla para el agente**: el nombre vigente es el del
checklist (S7); la guía aporta la foto y la localidad, no la nomenclatura. Los 268+370 casos son
material de curación para la herramienta de actualización (S13).

## Pendiente de P2 (siguiente paso concreto)

- Extraer las imágenes con `pdfimages` y unirlas al índice (taxon → imagen). La guía pesa parte
  de los 376 MB de `1. Catalogos Nacional/`; conviene extraer por rangos de página y sólo las
  especies que el banco de entrenamiento necesita primero.
- Muestrear 5-10 fotos por grupo lookalike del banco v1 para validar que la calidad alcanza
  ( dorsal/ventral, escala).