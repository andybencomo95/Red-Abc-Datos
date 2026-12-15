# Notas — deriva nomenclatural guía↔checklist: resultado de la curaduría

## Estado ACTUAL (quinta ronda: cruce BOA sin paréntesis)

| Estado | Casos | Evidencia |
| --- | --- | --- |
| `confirmado` | 11 | columna "género anterior" del checklist |
| `confirmado_curado_externo` | 69 | LepIndex/IRMNG, Zhang & Grishin 2021/2023, Pyrcz 2022, autor+año |
| `confirmado_externo_funet` | 66 | especie bajo ambos géneros en funet/LepIndex + BOA |
| `confirmado_externo_boa` | 43 | BOA: combinación de la guía con autor+año idéntico (21) + cruce sin paréntesis (22) |
| `confirmado_externo_familia` | 24 | desambiguación por familia de la página de la guía |
| `confirmado_fuente_corpus` | 16 | guías de familia 2020/2022/2023 |
| `confirmado_externo_gbif` | 8 | GBIF mismo taxón |
| `requiere_revision` | 31 | epítetos únicos cuyo género de guía no figura en funet ni BOA (posibles géneros muy nuevos o errores tipográficos de la propia guía) |

**Total confirmado: 237 de 257 (92%)**. Los 31 restantes comparten un patrón: el género que usa la
guía para esas especies no tiene página ni en funet ni en BOA (p. ej. Aesculayge, Alerema,
Alychna, Argentaria, Asymma, Autochton, Blubella) — géneros descritos en la literatura más reciente
que lo que esos repositorios indexan, o erratas de la propia guía. Verificarlos exige la
publicación original de cada género (buscador de literatura taxonómica): tarea de curador con
acceso a bibliografía, no automatizable con los repositorios públicos.

## Estado al cierre de la ronda anterior (histórico)

| Estado | Casos | Evidencia |
| --- | --- | --- |
| `confirmado` | 11 | columna "género anterior" del checklist |
| `confirmado_curado_externo` | 69 | LepIndex/IRMNG, Zhang & Grishin 2021/2023, Pyrcz 2022, autor+año |
| `confirmado_externo_funet` | 66 | especie bajo ambos géneros en funet/LepIndex + BOA |
| `confirmado_externo_familia` | 24 | epíteto ambiguo desambiguado por la familia de la página de la guía |
| `confirmado_externo_boa` | 21 | BOA lista la combinación de la guía con el MISMO autor y año que el checklist |
| `confirmado_fuente_corpus` | 16 | guías de familia 2020/2022/2023 |
| `confirmado_externo_gbif` | 8 | GBIF mismo taxón |
| `requiere_revision` | 53 | 27 con autor/año distinto (riesgo de homonimia real) + 26 sin listing BOA |

**Total confirmado: 215 de 257 (84%)**. Los 53 restantes: 27 muestran autor/año distinto en BOA
(posible homonimia real — requieren lectura caso por caso) y 26 no figuran con formato
parenterizado en la página del género. La vía que funcionó para casi todos: la página de BOA del
género de la guía lista "Género epíteto (Autor, año)"; si autor+año coincide con el checklist, se
confirma.

## Estado al cierre de la ronda anterior (histórico)

| Estado | Casos | Evidencia |
| --- | --- | --- |
| `confirmado` | 11 | columna "género anterior" del propio checklist |
| `confirmado_curado_externo` | 69 | LepIndex/IRMNG (sinonimia), Zhang & Grishin 2021/2023, Pyrcz et al. 2022, identidad autor+año |
| `confirmado_externo_funet` | 66 | funet/LepIndex + BOA: la especie figura bajo ambos géneros |
| `confirmado_fuente_corpus` | 16 | guías de familia del corpus 2020/2022/2023 |
| `confirmado_externo_gbif` | 8 | GBIF resuelve ambos nombres al mismo taxón |
| `requiere_revision` | 98 | casos ambiguos o sin página funet: quedan para curador |

**Total confirmado: 170 de 257 (66%)**. La tercera ronda usó las páginas de funet (espejo de
LepIndex + referencias BOA) por género: si la especie con epíteto único figura bajo el género de
la guía Y bajo el género del checklist, la diferencia de combinación queda documentada.

## Estado al cierre de la ronda anterior (histórico)

| Estado | Casos | Evidencia |
| --- | --- | --- |
| `confirmado` | 11 | columna "género anterior" del propio checklist |
| `confirmado_curado_externo` | 69 | LepIndex/IRMNG (sinonimia), Zhang & Grishin 2021/2023, Pyrcz et al. 2022, identidad autor+año |
| `confirmado_fuente_corpus` | 16 | guías de familia del corpus 2020/2022/2023 usan el género nuevo |
| `confirmado_externo_gbif` | 8 | GBIF resuelve ambos nombres al mismo taxón (usageKey) |
| `requiere_revision` | 164 | ver nota abajo: no automatizable con garantía |

Total confirmado: **104 de 257 (40%)**. Cada fila de
`data/equivalencias_nomenclatura.csv` lleva su evidencia y su fuente.

## Por qué el resto no se confirmó automáticamente (hallazgo, no excusa)

- **El backbone de GBIF acepta ambos nombres como válidos en paralelo** para varios taxones
  (p. ej. `Actinote neleus` y `Hyalothyrus neleus` son ACCEPTED con claves distintas): la base
  externa contiene la misma fractura que queremos resolver.
- **Los matcheos difusos engañan**: el nombre de la guía `Actinote eresia` fue emparejado por GBIF
  con `Actinote erebia` — otra especie. Confiar en "match" habría corrompido el dato.
- La mayoría de los nombres del checklist (2021) devuelven `DOUBTFUL` o coincidencia sólo a nivel
  de género: no hay resolución automática posible sin comparar autor y año en la literatura.

## Receta de curador para las 164 restantes (tarea acotada, humana)

Para cada fila: tomar el taxon del checklist con **autor y año** (ya está en
`checklist_2021.csv`) y el nombre de la guía; verificar en la literatura taxonómica reciente
(Butterflies of America, las publicaciones de Pyrcz/Willmott para Satyrinae, Zhang/Grishin para el
resto, o una obra de referencia del grupo) que la combinación de la guía y la del checklist son la
misma especie. Sólo entonces marcar `confirmado` con la cita. **Jamás** por parecido del nombre.

## Consecuencia para el agente

S6 manda: el nombre que el agente entrega es el del **checklist**, con la cita. Los nombres de la
foto-guía se usan sólo para enlazar fotos, y sólo si el par está `confirmado` en este archivo.
Los 164 casos pendientes **no bloquean**: ninguna de las especies del catálogo de RedABC ni de los
grupos lookalike del banco quedó en la cola.