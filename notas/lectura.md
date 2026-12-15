# Notas de lectura — extracción del checklist 2021

## Fuente y método

- Archivo: `Contexto/1. Catalogos Nacional/1. Lista de Chequeo de Mariposas de Colombia.pdf`
  (300 páginas; Garwood, Huertas, Ríos-Málaver & Jaramillo, 2021; ISBN 978-958-49-2782-8).
- Método: `pdftotext -layout` a texto completo → `scripts/parse_checklist.py` (división por
  huecos de 2+ espacios; sin columnas adivinadas, sin datos externos).
- Salidas: `data/checklist_2021.csv`, `data/checklist_2021.json`, `data/checklist_familias_tabla2.csv`.

## Estructura del documento (páginas del PDF)

| Sección | Páginas | Numeración | Columnas |
| --- | --- | --- | --- |
| `especies` | 22–159 | 1 → 3.642 (sin huecos) | taxon+autor+año, género anterior, endémica (E), rango |
| `subespecies` | 161–239 | 1 → 2.085 (sin huecos) | igual + endémica (e minúscula) |
| `endemicas` (Anexo 1) | 240–260 | 1 → 289 | taxon+autor+año, género anterior |
| `posibles` (Anexo 4) | 261–274 | 1 → 234 | taxon+autor+año, género anterior, rango |

Las cabeceras de familia (…idae), subfamilia (…inae), tribu (…ini) y subtribu van intercaladas y
se propagan hacia abajo; quedan en las columnas `family/subfamily/tribe/subtribe`.

## Conteos y validaciones cruzadas

- 3.642 especies / 2.085 subespecies / 289 endémicas / 234 posibles — sin huecos de numeración.
- Tabla 2 (“Abundancia de géneros y especies por familia”, pp. 14-15) suma **3.642 especies y
  752 géneros**: cuadra exacto con el total extraído.
- Por familia coincide con Tabla 2 salvo dos erratas de origen: **Riodinidae 725 filas vs 726 en
  la tabla** y **Nymphalidae 1.122 filas vs 1.121** (el total sí cuadra: es discrepencia interna
  del documento, no error de extracción; no se “corrige” inventando).
- Anexo 1 (289 endémicas = 7,9% de las especies, coincide con la cifra del MADS 2021) es
  **subconjunto exacto** de las 301 filas marcadas E en la lista principal.
- Spot-check: 12 entradas al azar (4 por sección) re-extraídas del PDF: 12/12 OK en número, taxon
  y rango.

## Anomalías y decisiones (leer antes de usar los datos)

1. **Columna “Foto” ilegible en texto**: en el PDF las fotos se marcan por color/negrita, que
   `pdftotext` pierde. Se eliminó la columna `foto`; lo que aparecía ahí era desborde del rango.
2. **Rangos que se envuelven**: 13 filas tienen rango que continúa más allá del ancho de línea;
   el fragmento se guardó aparte en `rango_desbordado` (no se une a adivinar: p. ej. "Guiana"+"s"
   podría ser "Guyanas", pero no se asume). Curables a mano desde el PDF.
3. **E de “endémica” vs E de “Este”**: 8 filas usan "E" como *East* dentro del rango
   ("CO E slope", "far E CO-VZ"). La detección de endemismo sólo toma la E como marca aislada
   antes del rango; aun así, verificar con el Anexo 1 para el dato oficial de endemismo.
4. **Endemismo, dos definiciones**: 301 filas con E vs 289 del Anexo 1; las 12 adicionales tienen
   rango más amplio (p. ej. `CO-BO,BR,GF`). Para el agente: la cifra oficial de endémicas es la
   del Anexo 1 (289) y se cita como tal.
5. **El “3.877” de prensa no está en este documento**: el checklist declara 3.642 especies
   confirmadas (+2.085 subespecies numeradas aparte = 5.727 taxa). Las cifras 3.877 (nota de
   prensa Humboldt 2024) y ~3.949/3.950 (libros 2024) circulan asociadas al checklist pero no
   aparecen en él. El agente debe decir 3.642 citando el checklist y mencionar la nota de prensa
   sólo si se la pide, con su fuente.
6. **`taxon_autor_anio`** conserva el texto impreso (taxon + autor + año juntos); no se separa por
   heurística para no corromper paréntesis ni autores compuestos.
7. **Género anterior**: 481 filas lo traen (coincide con la nota del documento: cambios de género
   en Hesperiidae, Riodinidae y Satyrinae).
8. **Códigos de rango**: 483 tokens distintos. `CO` = Colombia es seguro; el resto son códigos
   ISO-2 inferidos (VZ, EC, PE, BR, BO, PA, GY, MX, US, AR, CR, GT, HN, NI, SU…). El agente debe
   tratarlos como inferidos hasta validar el diccionario contra otra fuente del corpus.