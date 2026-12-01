# Control de entrega — revisión del 1 de diciembre de 2026

| Requisito | Evidencia | Estado / límite |
|---|---|---|
| Recolección escrita y hablada | Notebook consolidado: PDF, API Wikipedia, SRT; registro de fuentes | Código recuperado; extracción histórica, sin repetir llamadas |
| Limpieza y unificación | 24 documentos, 223.194 palabras; 26 registros comparables, 59.584 palabras | Reproducido en modo local |
| Resumen global e insights | Bloque 7, síntesis global y resumen extractivo reconstruido | Ejecutado: 7.200 / 6.730 palabras; no es la exportación histórica de 6.542 |
| Dos visualizaciones de contenido | Figuras temáticas y CSV de frecuencias en resultados | Valores reproducidos |
| M1–M3 | Motor, perfiles históricos y métricas | Perfiles de texto/audio verificados a partir de vectores; faltan los juicios originales de 15 consultas |
| Ampliación narrativa | Scripts, registro de revisión, CSV de evaluación | Ejecución histórica local del autor; juicios asistidos por IA pendientes de ratificar |
| Ejemplo de ejecución | README, aplicación, resultados de ranking de la extensión | La app funciona con los datos privados del autor; no se ha probado instalación limpia en este entorno |
| README y esquema | README.md | Redactado, pendiente de revisión final del autor |
| Código y resultados | Notebook, scripts, CSV y figuras | Compilación y análisis local; regeneración de embeddings opcional no ejecutada |
| GitHub independiente | Paquete preparado para revisión/publicación | Pendiente de subir y comprobar acceso |

## Comprobaciones efectivas

Se ejecutaron secuencialmente las celdas Python del notebook con los archivos del ZIP privado y de V1, en un directorio temporal, sin llamadas a red y sin el modelo semántico instalado. El lector SRT alternativo reprodujo los resultados con los SRT guardados. Se obtuvieron las matrices TF-IDF (26, 3403) y (26, 2751), 413 fragmentos NLP y 260 filas temáticas. Se verificaron los perfiles por modalidad a partir de los 890 vectores guardados: diferencias máximas 1,49e-8 (texto) y 2,98e-8 (audiovisual). No se repitió la descarga ni la inferencia real. Los resultados nuevos del resumen no sustituyen los históricos.

## Antes de publicar

1. Revisar los 44 juicios de relevancia y modificar el CSV valorado si procede; repetir el script de métricas y actualizar el README y la gráfica si cambian.
2. Si se conservan las 15 consultas y juicios originales de M1–M3, incorporarlos y reproducir las métricas; si no, mantener la limitación expresamente indicada, sin fabricar juicios originales.
3. Mantener el corpus, los SRT, los argumentos, los embeddings y los perfiles fuera del repositorio. Verificar que la subida no incluya `.venv`, credenciales o copias privadas. Revisar las atribuciones y licencias de la base derivada antes de redistribuirla.
4. Publicar un repositorio separado, verificar README, notebook, resultados, figuras y enlace, y entregar por el campus.

No se afirma una reproducción integral de las evaluaciones originales. El repositorio público contiene código y resultados agregados; la ejecución completa depende de las copias privadas autorizadas. No se ha publicado todavía en GitHub.
