# Paquete de curador — Ronda 6 de nomenclatura (2026-12)

Ronda 6 cerró los 31 casos `requiere_revision` de `equivalencias_nomenclatura.csv`:
28 confirmados con evidencia externa (ver columna `evidencia` del CSV) y 3 pares
falsos por epíteto/homonimia. Este paquete reúne los taxas de la guía que quedaron
**sin correspondencia en checklist_2021.csv** para decisión del curador (añadir al
checklist o verificar contra el PDF oficial 2021). Las páginas quedaron con
`nivel=sin_match` en `fotoguia_indice.csv`.

## Casos 1-3: par falso deshecho (guía documenta un taxa real ausente del checklist)

### 1. Autochton reducta (Mabille & Boullet, 1919)
- Guía: pág. 62 — Hesperiidae / Eudaminae / Eudamini.
- Identidad verificada: BOA `butterfliesofamerica.com/L/t/Autochton_a.htm` —
  "Autochton reducta (Mabille & Boullet, 1919) Reduced-saddle Skipper
  Panama, Colombia, Venezuela, Trinidad". GBIF: género Autochton aceptado
  (sin. Cecrops, Cecropterus, Rhabdoides).
- Por qué no se enlazó: el único `reducta` del checklist es la pierida
  `Catasticta reducta A. Butler, 1896` (#1273, Pierinae) — especie distinta
  (autor-año diferente, familia diferente). Emparejamiento por epíteto solo.
- Sugerencia al curador: verificar contra el PDF oficial del checklist 2021
  (búsqueda sugerida: `reducta Mabille Boullet 1919 Eudaminae Colombia`).
  Si el checklist oficial la omite, es un faltante del checklist, no de la guía.

### 2. Euptychoides albofasciata (Hewitson, 1869)
- Guía: págs. 1159-1160 — Nymphalidae / Satyrinae / Satyrini.
- Identidad verificada: BOA `.../Euptychoides_a.htm` — "Euptychoides albofasciata
  (Hewitson, 1869) TL: Ecuador"; GBIF: especie aceptada (key 1903636),
  sin. `Eutychia albofasciata`.
- Por qué no se enlazó: los únicos `albofasciata` del checklist son pieridas
  (`Catasticta albofasciata Lathy & Rosenberg, 1912`, #1250 y sus subespecies
  #613/#614) — homonimia entre familias, especies distintas.
- Sugerencia: buscar `Euptychoides albofasciata Hewitson 1869` en el PDF oficial;
  el satirino no debería confundirse con la Catasticta.

### 3. Themone poecila Bates, 1868
- Guía: pág. 681 — Riodinidae / Riodininae / Riodinini.
- Identidad verificada: Wikispecies (Themone Westwood, [1851], Riodinidae
  Riodinini): "T. pais – T. poecila – T. pulcherrima"; NCBI Taxonomy taxid
  3142075: "Themone poecila Bates, 1868" (= `Isapis poecila (Bates, 1868)`).
- Por qué no se enlazó: el único `poecila` del checklist es la ithomiina
  `Ceratinia poecila (Bates, 1862)` (#2540, Danainae) — homonimia Bates 1862
  (Nymphalidae) vs Bates 1868 (Riodinidae), especies distintas.
- Sugerencia: buscar `Themone poecila Bates 1868` / `Isapis poecila` en el PDF
  oficial; si falta, es faltante del checklist.

## Casos 4-5: relacionados, ya en sin_match de rondas anteriores (informativo)

### 4. Blubella patrobas patrobas (Hewitson, 1867) — guía pág. 140
### 5. Blubella patroclus patroclus (H. Druce, 1907) — guía pág. 140
- En la ronda 6 quedó confirmado el género **Blubella Grishin, 2019**
  (Catálogo Taxonômico da Fauna do Brasil en GBIF: `Blubella azeta/blanda/etna/
  miodesmiata` aceptadas con las antiguas `Microceris ...` como sinónimos;
  `Microceris patrobas patrobas` también figura como sinónimo en ese catálogo).
- El checklist colombiano 2021 no contiene `patrobas` ni `patroclus`: si el
  curador los añade, el género correcto actual es Blubella, no Microceris.

## Contexto de la ronda 6

- Fuente de los géneros nuevos de la guía (mayoría): serie genómica
  Grishin/Cong/Zhang — Insecta Mundi 2019:731 (50 géneros nuevos), 2022:914 y
  2022:921 (cambios y combinaciones nuevas), TTR 9:3 (2021), Euptychiina
  (Espeland et al. 2023, Zenodo 10.5281/zenodo.79094xx), Pyrcz, Espeland &
  Willmott 2023 (clado Pronophila; Boyeriana), Bálint & Salazar Escobar 2003
  (Fasslantonius), Viloria, Andrade-C & Henao 2019 (Nubila).
- Detalle completo por caso: `equivalencias_nomenclatura.csv` (columnas
  `evidencia` y `fuente_verificacion`).
- Nota operativa: butterfliesofamerica.com aplica rate-limit agresivo; para
  futuras rondas, espaciar las consultas o preferir GBIF/NCBI/Zenodo/Wikispecies.
