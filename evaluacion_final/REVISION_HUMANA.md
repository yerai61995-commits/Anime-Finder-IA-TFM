# Revisión de relevancia por el autor — 2 de diciembre de 2026

Se conservaron los rankings originales y las notas asistidas por IA. El autor respondió las mismas cinco consultas y asignó notas de 0 a 3 a 43 de los 44 pares consulta–QID, mediante un formulario en conversación. Q1/Gintama (Q764135) quedó sin nota («No sé»). No se le asigna cero ni se sustituye por la nota de IA. La revisión no es ciega ni independiente: el autor había visto algunas notas y explicaciones iniciales. No se verificaron externamente todos los argumentos de las obras.

## Acuerdo de valoraciones

| Consulta | Notas disponibles | Acuerdo exacto | Acuerdo binario (≥2) |
|---|---:|---:|---:|
| Q1 | 7 | 1 | 1 |
| Q2 | 8 | 4 | 4 |
| Q3 | 10 | 8 | 9 |
| Q4 | 8 | 6 | 8 |
| Q5 | 10 | 6 | 10 |
| Total | 43 | 25 (58,14 %) | 32 (74,42 %) |

Q1 presenta divergencias de criterio sobre superación personal frente a progresión de poder; en Q2 hay divergencias sobre la dirección de las relaciones románticas. Se registran las respuestas del autor tal como fueron emitidas: no se afirma que todas satisfagan una definición estricta de relevancia ni que sean una verdad de referencia. El acuerdo es descriptivo, no corregido por azar.

## Comparación principal: las mismas cuatro consultas completas (Q2–Q5)

| Valorador | Motor | Precision@3 | Hit@3 | MRR@5 | NDCG@3 |
|---|---|---:|---:|---:|---:|
| IA histórica | Etiquetas | 0,1667 | 0,50 | 0,3958 | 0,3600 |
| IA histórica | Narrativa + etiquetas | 0,4167 | 0,75 | 0,6250 | 0,6080 |
| Autor | Etiquetas | 0,2500 | 0,50 | 0,4375 | 0,3905 |
| Autor | Narrativa + etiquetas | 0,5833 | 0,75 | 0,6250 | 0,6644 |

Se excluye Q1 de ambos conjuntos en la comparación principal para evitar sesgos por el juicio ausente. Se emplean las posiciones originales, sin eliminar resultados ni reordenar rankings. Se mantienen las fórmulas, el umbral ≥2, el ideal NDCG restringido a la unión de top 5 y el promedio por consulta del experimento inicial.

## Sensibilidad: cinco consultas

Se comprueba por separado qué sucedería si el único juicio desconocido fuese 0, 1, 2 o 3. En los cuatro escenarios, las métricas agregadas del autor resultan idénticas: Gintama ocupa la cuarta posición narrativa y la 51 en etiquetas en Q1, no altera las tres primeras posiciones ni el primer relevante, y el ideal de NDCG@3 ya contiene tres notas de 3. Esto no equivale a haber obtenido una nota humana de Gintama.

| Motor | Precision@3 | Hit@3 | MRR@5 | NDCG@3 |
|---|---:|---:|---:|---:|
| Etiquetas | 0,4000 | 0,60 | 0,5500 | 0,4856 |
| Narrativa + etiquetas | 0,6667 | 0,80 | 0,7000 | 0,7315 |

## Interpretación

La ventaja media narrativa se mantiene con ambos criterios de valoración y en todos los escenarios examinados. La consulta de apocalipsis zombi sigue sin recuperar un resultado con relevancia ≥2. Las discrepancias de Q1 y Q2 muestran la necesidad de una rúbrica más precisa y evaluadores independientes. No se trata de una prueba de significación estadística ni de una estimación de rendimiento general. Se conservan las métricas y figuras históricas del experimento de cinco consultas asistido por IA, así como los modelos M1–M3, sin modificaciones.

## Reproducción

Desde la raíz, ejecutar `python evaluacion_final/comparar_revision_humana.py` con pandas y numpy instalados. Lee las notas históricas y `evaluacion_narrativa_humana.csv`, y genera tres CSV separados: acuerdo, métricas agregadas y detalle por consulta. No requiere APIs, datos privados ni nuevos embeddings.
