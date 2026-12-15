# Notas — glosario (P4)

## Hecho

`agente-datos/data/glosario.csv` — 21 entradas en dos bloques:

1. **Pares nombre científico ↔ nombre colombiano** (6, todos con fuente del corpus):
   `Danaus plexippus` = mariposa monarca (dos libros) · `Siproeta stelenes` = mariposa verde
   malachita (Alas que cuentan historias) · `Caligo` = mariposa búho (ficha RedABC) ·
   `Morpho helenor` = Morpho azul (ficha RedABC) · `Colobura dirce` = Colobura Cebra (ficha
   RedABC) · `Adelpha barnesia` = tachuelo (Cornare).
2. **Vocabulario técnico con explicación llana** (15): familia/subfamilia/tribu, especie vs
   subespecie, endémica, nombre válido/sinónimo/género anterior, códigos de rango, mariposa
   diurna vs polilla, planta hospedera, crisálida, zoocría, mimetismo batesiano/mulleriano,
   zonas altas/medias/bajas — con la fuente (instrucciones del checklist, libro Alas, guía
   Cordillera Central, fichas de RedABC).

## Brecha conocida y documentada (no se adivinó)

- El libro Cornare tiene una tabla "Nombre común" por especie, pero su maquetación (columna
  derecha con zonas y plantas hospederas, fuentes con codificación rota) **no se pudo extraer
  de forma confiable**: el parser autom sólo recupera pares basura. Queda una pareja verificada
  a mano (`Adelpha barnesia` = tachuelo). Para escalar el glosario hará falta extracción
  posicional fina o revisión visual por página — tarea acotada, no automática.
- La deriva nomenclatural guía↔checklist (268 casos, P4 de la lista de tareas) sigue pendiente:
  el glosario debe fijar el nombre vigente (checklist) y registrar el de la guía como sinónimo
  operativo para las fotos.
- Los códigos de rango distintos de CO quedaron marcados `inferido` (ISO-2) hasta validar el
  diccionario contra otra fuente del corpus.

## Regla de uso (S7)

El agente entrega los dos registros: científico primero, coloquial junto, con la fuente cuando
la pidan. Si un par no está en el glosario, no inventa el nombre colombiano.
## Ampliación desde el libro Cornare (segunda pasada)

Extracción posicional sobre el texto del libro (el nombre común va al final de la página n y la
ficha de la especie al inicio de la página n+1). Pares recuperados y verificados con página:

- `Adelpha barnesia` = tachuelo (p. 45) · `Colobura dirce` = clavel amarillo (p. 93)
- `Danaus plexippus` = casco de vaca (p. 95) · `Heliconius doris` = granadilla (p. 101)
- `Parides eurimedes` = pastos (p. 114, marcado `revisar`: coincide con un nombre de departamento)

**Resto del libro sin resolver**: la mayoría de las páginas llevan el nombre común en una fuente
que `pdftotext` no decodifica (sale como `3# (#/5ǫǙ`). Escalar a las ~150 especies restantes
requiere OCR de esa franja de la página o revisión visual — queda documentado como tarea, no como
dato inventado. Hoy el glosario tiene 22 entradas.

## Intento de OCR (tercera pasada) — sin resultado

Se intentó recuperar los nombres restantes del Cornare por OCR: motor tesseract sólo en inglés,
se bajó `spa.traineddata` (2,3 MB) y se probó la franja inferior de la página 45 a 300 DPI.
Resultado: la franja decorativa dice "Nombre científico ✽ Nombre común" y sobre ella sólo hay
texto de descripción; **el nombre no aparece como texto ni como glifo legible en esa zona** —
los 114 nombres comparten un fragmente idéntico e ilegible. Conclusión: los nombres comunes
restantes requieren revisión visual del libro impreso, no automatización. Queda como tarea
documentada, sin datos inventados.
