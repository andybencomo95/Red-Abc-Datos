# Notas — join fino imagen↔pie de foto (refinamiento de P2b)

## Hecho

`agente-datos/scripts/join_fino_imagenes.py` renderiza cada página de la foto-guía (150 DPI),
reconstruye la retícula 3×4 desde las coordenzas de `pdftotext -bbox` y recorta cada foto con PIL,
etiquetándola con la especie de su pie. Resultado sobre las 19 páginas de los grupos lookalike del
banco:

- **219 tiles etiquetados, 219/219 con nombre de especie** (77 taxones distintos).
- Índice: `agente-datos/data/fotoguia_imagenes_etiquetadas.csv` (página, fila, columna,
  `taxon_pie`, número de foto, archivo).
- Imágenes: `agente-datos/imagenes/tiles/<taxon>/p<page>_c<col>_r<row>.png`.
- **Verificado visualmente**: el tile etiquetado `Morpho helenor` muestra un Morpho azul real y el
  etiquetado `Caligo atreus` muestra la mariposa búho con sus ocelos.

## Limitaciones conocidas

- La detección de filas falla en alguna página (p. 1033 dio 3 filas en vez de 4; p. 1042, 2): las
  fotos de esa fila no se recortan. Re-ejecutable por página cuando haga falta.
- La etiqueta sale del pie de foto impreso, tal cual (incluye subespecies como
  `Morpho helenor macrophthalmus`); **no** se ha reconciliado con el checklist — para eso está el
  archivo de deriva nomenclatural.
- Cada tile es un recorte de la renderización (incluye fondo de la página); si se quisieran fotos
  limpias, el siguiente paso es recortar el objeto imagen vía `pdfimages` con las coordenzas.

## Uso previsto

Es la materia prima del banco de entrenamiento por foto: cada caso lookalake del banco tiene ahora
fotos reales con etiqueta verificable contra el pie de foto de la guía (que a su vez se cruza con el
checklist cuando no hay deriva).