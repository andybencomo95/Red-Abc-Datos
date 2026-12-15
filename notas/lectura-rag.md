# Notas — corpus RAG con citación obligatoria (P3, capa de datos)

## Hecho

`agente-datos/rag/corpus.jsonl` — 258 chunks, todos con `fuente`, `tipo`, `titulo`, `cita` y
`texto`:

| tipo | chunks | origen |
| --- | --- | --- |
| `pagina_redabc` | 97 | las 18 páginas cosechadas de redabc.org (`WebCloandaRedABC-COLOMBIA/data/markdown/pages/`) |
| `checklist` | 140 | texto narrativo del checklist 2021 (resúmenes y anexos; NO la tabla de especies) |
| `doc_repo` | 12 | `docs/00-contexto-redabc.md`, `docs/01-fuentes-de-datos.md` |
| `nota_extraccion` | 9 | las notas de este proyecto (`agente-datos/notas/`) |

Chunks de ~1.200 caracteres con solape de 150, ids únicos, generados por
`scripts/build_rag.py` (determinista; re-ejecutable tras cada re-cosecha).

## Decisión de arquitectura (respetando lo diferido a ingeniería)

- **Narrativa → RAG**: los chunks de `corpus.jsonl` son lo que cualquier implementación de
  recuperación (embeddings, BM25, híbrido) consume. La elección concreta de motor queda diferida
  (sección "Diferido a la fase de ingeniería" de la spec).
- **Taxonomía → consulta estructurada, NO RAG**: las 5.772 filas del checklist y el índice de la
  foto-guía se consultan por campo (nombre, familia, departamento), no por similitud de texto.
  Meter 3.642 especies como texto degradaría la recuperación y la citing.
- **Cita obligatoria (S6)**: cada chunk arrastra su cita en formato humano ("RedABC, 'Tienda
  Virtual de Mariposas', https://www.redabc.org/tiendavirtual/ (capturado 30-nov-2026)"), de modo
  que la respuesta puede mostrar la fuente sin recomponerla. Regla NN/g aplicada: la cita va junto
  a la afirmación que sostiene y con etiqueta con nombre real de la publicación, no "Fuente".

## Pendiente

- Motor de recuperación y umbral de "no encontré respuesta" (deriva a S14).
- Verificación de citas: prueba de que cada afirmación del agente apunte al chunk correcto
  (banco de entrenamiento, sección Entrenamiento).