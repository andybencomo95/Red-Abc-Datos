# Red-Abc-Datos

Datos curados del agente identificador de mariposas de Colombia. **Fuente única de verdad
(S6)**: el agente solo responde con lo que está aquí (y en la web de RedABC), citando fuente.

## Contenido

```
data/
  checklist_2021.csv/.json   lista de chequeo 2021 (Garwood, Huertas, Ríos-Málaver,
                             Jaramillo): 3.642 especies, 2.085 subespecies, 289 endémicas,
                             752 géneros — la cifra oficial es 3.642 (S11)
  equivalencias_nomenclatura.csv  265/268 pares guía(2024)↔checklist(2021) confirmados
                             con evidencia (99%); 3 homonimias falsas documentadas
  fotoguia_indice.csv        foto-guía 2024 → páginas (3.899 taxones) + enlaces
                             via_equivalencia al checklist
  caracteres_regionales.csv  evidencia regional por departamento (guias nacionales + legacy)
  regionales_gbif.csv        presencia por departamento desde ocurrencias GBIF.org Colombia
                             (15.909 filas, 2.250 taxones, 33 departamentos; match estricto
                             de especie; generado por scripts/importar_gbif_regional.py,
                             crudo en raw/gbif_regional/ - excluido de git)
  caracteres_lookalike.csv   grupos de especies parecidas con su carácter diagnóstico
  glosario.csv               términos científicos + coloquiales colombianos
  fichas_especies_v1.md      7 fichas con voz del agente
notas/                       bitácoras de extracción y decisiones de curaduría
rag/corpus.jsonl             258 chunks de RedABC + checklist, citation-ready
imagenes/procedencia/        manifiestos con URL + licencia + obs_id de cada foto
                             usada (permite re-descargar cualquier imagen)
```

## Reglas

- El agente **nunca inventa**: si el dato no está aquí ni en la web de RedABC, lo declara.
- Actualización (S13): solo fuentes aprobadas, propuesta del agente + **aprobación humana**
  (curador), cada cambio versionado con fecha, fuente y autor. Proceso en
  `notas/regimen-recoleccion.md`.
- Las imágenes pesadas (71 GB) NO viven en este repo: están en el PC y en sus fuentes
  originales, re-descargables vía los manifiestos de `imagenes/procedencia/`.
