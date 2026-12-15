# Notas — extracción de imágenes (P2b)

## Hecho

- `pdfimages -png` sobre la foto-guía 2024, por rangos de página de los grupos lookalike del
  banco (Morpho 1110-1113, Caligo 1118-1120, Siproeta 1041-1042, Colobura 1033-1034, Hamadryas
  976, Mechanitis 817-819, Danaus 806, Heliconius 892-894).
- Resultado: **222 archivos PNG, 26 MB, 77 taxones** enlazados en
  `data/fotoguia_imagenes_manifiesto.json` (taxon → páginas → carpeta).
- Imágenes verificadas visualmente: son fotografías reales de especímenes (dorsal/ventral).

## Limitación conocida — el join es por página, no por imagen

- Cada página trae 9-12 fotos en retícula 3×3; el join actual es taxon → **página** → todas las
  imágenes de esa página. Sirve para entrenamiento con candidatos (la página contiene la especie
  objetivo junto a sus vecinas, que son justamente los lookalikes) pero **no** identifica qué
  archivo es cada especie.
- `pdfimages` también extrae las máscaras de transparencia por separado (~36 objetos por página
  para 9-12 fotos): hay archivos duplicados (imagen + smask). Hay que depurar antes de contar.
- Refinamiento siguiente (para P3 o el banco v2): alinear por posición de retícula — el orden de
  lectura de las imágenes (fila por fila) contra el orden de los epígrafes de la página, y
  limpiar smasks. Hasta entonces, tratar el join por página como candidatos, no como etiqueta.

## Riesgo observado

- Una foto de la página 1110 (rango Morpho) resultó ser una mariposa hoja-muerta: las páginas
  pueden incluir especies vecinas de la misma subfamilia/tribu. Confirma que el join fino por
  imagen es necesario antes de usar las fotos como etiqueta de entrenamiento.