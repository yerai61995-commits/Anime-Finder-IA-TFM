# Bloque 19. Evaluación exploratoria del recomendador narrativo V2

## Objetivo y datos
Comparar el buscador narrativo (65 % similitud de argumento + 35 % similitud de etiquetas + bonificación temática) con el buscador basado solo en etiquetas (con la misma bonificación). Ambos se ejecutaron sobre la misma muestra: 145 registros candidatos, 100 QID distintos y 105 argumentos distintos. El ranking deduplica por QID, no necesariamente por franquicia.

La ejecución local del usuario con embeddings reales generó `evaluacion_narrativa_v2.csv`. Se conservaron los cinco primeros resultados de cada método por consulta y su unión por QID (44 pares consulta-obra). El CSV valorado conserva las puntuaciones y posiciones originales. Los juicios fueron propuestos por ChatGPT con apoyo de los argumentos recopilados y conocimiento general de las obras; no son juicios humanos independientes, ni una verificación externa de cada obra. Estas notas históricas no se presentan como humanas. La revisión posterior del autor se conserva en un archivo separado.

## Método
Escala: 0 = no pertinente; 1 = coincidencia débil; 2 = relevante parcial; 3 = alta relevancia. El umbral binario es >=2. Se interpreta la intención principal de la consulta: p. ej., la progresión deportiva de Hajime no Ippo encaja con la superación aunque no se afirme que Ippo sea el mejor del mundo. En reencarnación, el traslado a otro mundo sin renacimiento literal recibe 2 si el resto encaja. Se mantiene una nota por consulta y QID para ambos rankings; en un par el representante de catálogo difiere entre métodos, por lo que la valoración es a nivel de obra y no de temporada.

Precision@3 = relevantes en los tres primeros / 3. Hit@3 = al menos un relevante en los tres primeros. MRR@5 = inverso de la posición del primer relevante entre los cinco primeros (0 si ninguno). NDCG@3 = DCG@3 / DCG ideal@3 con ganancia 2^relevancia - 1 y descuento log2(posición + 1). El ideal procede del conjunto combinado de los top 5, no del universo completo; si el ideal es cero, NDCG es cero. Se promedian las cinco consultas por igual. Las coincidencias débiles de grado 1 contribuyen al NDCG, aunque no a las métricas binarias.

## Resultados
| Métrica | Solo etiquetas | Narrativa + etiquetas |
|---|---:|---:|
| Precision@3 | 0,2000 | 0,4000 |
| Hit@3 | 0,6000 | 0,8000 |
| MRR@5 | 0,5167 | 0,7000 |
| NDCG@3 | 0,4880 | 0,6864 |

El NDCG mejora en tres consultas, empata en una y empeora en la de apocalipsis zombi. Ningún método recupera una obra con nota >=2 entre los cinco primeros en esta última consulta. El aumento relativo del NDCG es aproximadamente 40,65 %, condicionado a estos juicios y consultas. No demuestra superioridad general ni significación estadística. Las consultas son exploratorias, la muestra de candidatos no es aleatoria y la valoración está asistida por IA. La muestra original de 11 animes y los modelos académicos M1–M3 permanecen intactos.

## Decisiones y líneas futuras
Se detiene la extracción ampliada en 164 de 500 candidatos por restricciones de tiempo. Se recuperaron 148 propuestas y se excluyeron tres asociaciones cinematográficas incorrectas: quedan 145 asociaciones preliminares. La revisión no equivale a validación exhaustiva. El guardado progresivo permitirá reanudar la ampliación. En el futuro se recomienda separar harem inverso, mejorar deduplicación a nivel de franquicia, ampliar cobertura de géneros y usar consultas y evaluadores humanos independientes.

## Reproducción de métricas
Con pandas y numpy instalados, ejecutar `python calcular_metricas_narrativa.py` en esta carpeta. No requiere acceso a APIs ni generación de nuevos embeddings. Lee el CSV valorado y genera los dos CSV de métricas. Este script reproduce exclusivamente los juicios históricos asistidos por IA.

## Revisión posterior — 2 de diciembre

Se registraron 43 notas del autor y una respuesta desconocida. Véase [REVISION_HUMANA.md](REVISION_HUMANA.md) para el acuerdo, la comparación de las cuatro consultas completas y el análisis de sensibilidad de las cinco consultas. La revisión no es independiente ni ciega. No se alteran los CSV ni las figuras históricos.
