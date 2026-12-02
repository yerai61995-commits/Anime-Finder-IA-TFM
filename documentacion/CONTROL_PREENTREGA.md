# Control de entrega — revisión del 2 de diciembre de 2026

| Requisito | Evidencia | Estado / límite |
|---|---|---|
| Recolección escrita y hablada | Notebook consolidado: PDF, API Wikipedia, SRT; registro de fuentes | Código recuperado; extracción histórica, sin repetir llamadas |
| Limpieza y unificación | 24 documentos, 223.194 palabras; 26 registros comparables, 59.584 palabras | Reproducido en modo local |
| Resumen global e insights | Bloque 7, síntesis global y resumen extractivo reconstruido | Ejecutado: 7.200 / 6.730 palabras; no es la exportación histórica de 6.542 |
| Dos visualizaciones de contenido | Figuras temáticas y CSV de frecuencias en resultados | Valores reproducidos |
| M1–M3 | Motor, perfiles históricos y métricas | Perfiles de texto/audio verificados a partir de vectores; faltan los juicios originales de 15 consultas |
| Ampliación narrativa | Scripts, registro de revisión, CSV de evaluación | Ejecución local y recálculo de métricas verificados; 43 juicios del autor registrados aparte; uno desconocido; comparación reproducida, no independiente |
| Ejemplo de ejecución | README, aplicación, resultados de ranking de la extensión | Funcionamiento confirmado por el autor en la carpeta de entrega con los datos privados y el entorno existente; instalación limpia no probada |
| README y esquema | README.md | Actualizado con la navegación de la nueva interfaz; pendiente de revisión final del autor |
| Código y resultados | Notebook, scripts, CSV y figuras | Compilación y análisis local; regeneración de embeddings opcional no ejecutada |
| GitHub independiente | 34 archivos en el repositorio público Anime-Finder-IA-TFM | Publicación y acceso verificados |

## Comprobaciones efectivas

Se ejecutaron secuencialmente las celdas Python del notebook con los archivos del ZIP privado y de V1, en un directorio temporal, sin llamadas a red y sin el modelo semántico instalado. El lector SRT alternativo reprodujo los resultados con los SRT guardados. Se obtuvieron las matrices TF-IDF (26, 3403) y (26, 2751), 413 fragmentos NLP y 260 filas temáticas. Se verificaron los perfiles por modalidad a partir de los 890 vectores guardados: diferencias máximas 1,49e-8 (texto) y 2,98e-8 (audiovisual). No se repitió la descarga ni la inferencia real. Los resultados nuevos del resumen no sustituyen los históricos.

## Verificación posterior a la publicación

El 1 de diciembre de 2026 se publicó la rama `main` en [Anime-Finder-IA-TFM](https://github.com/yerai61995-commits/Anime-Finder-IA-TFM), commit `bdf443e6bd309fe7fef3c7210dc3fdf812aea910`. Se confirmó la presencia de los 34 archivos publicados, incluidos README, notebook, scripts, métricas y cuatro visualizaciones. El autor copió 21 archivos locales sin errores; `git check-ignore datos_privados/` confirmó que la carpeta está excluida. El recálculo local de la evaluación narrativa reprodujo Precision@3 (0,20 / 0,40), Hit@3 (0,60 / 0,80), MRR@5 (0,516667 / 0,700000) y NDCG@3 (0,488003 / 0,686387), en el orden etiquetas / narrativa. El autor confirmó que la aplicación de entrega funciona en su entorno existente. No se ha realizado una instalación limpia ni una evaluación independiente.

## Actualización de interfaz y comprobación del 2 de diciembre

La actualización visual se publicó el 1 de diciembre en el commit `3a9f5fce5e73791db45758c90c71283e329c96a1`. Modifica únicamente `app.py`, `README.md` y `.streamlit/config.toml`. La navegación distingue el Buscador IA (entrada principal), el Laboratorio IA (M1–M3), Investigación y Sobre el proyecto. El buscador prioriza el modo narrativo cuando los argumentos locales están disponibles. Los motores, el notebook y las métricas históricas se conservan. Se comprobó visualmente el funcionamiento de la búsqueda en la interfaz actualizada mediante las capturas del autor; no se ha documentado una nueva prueba exhaustiva de los demás apartados después del último retoque visual.

El 2 de diciembre se comprobó directamente en GitHub que la rama principal continúa en dicho commit, con 34 archivos publicados y sin rutas de datos privados, entorno virtual, archivos SRT ni `.env`. Esta comprobación de rutas no sustituye una auditoría de secretos o licencias. Posteriormente, se completó la revisión de las cinco consultas con 43 notas del autor y una respuesta desconocida; se mantuvieron las notas originales.

## Pendientes antes de la entrega oficial

1. La revisión exploratoria de relevancia del autor está documentada en `evaluacion_final/REVISION_HUMANA.md`. No se considera una evaluación ciega ni independiente. No es necesario inventar el juicio ausente; se efectuó un análisis de sensibilidad.
2. Si se conservan las 15 consultas y juicios originales de M1–M3, incorporarlos y reproducir las métricas; si no, mantener la limitación expresamente indicada, sin fabricar juicios originales.
3. Mantener el corpus, los SRT, los argumentos, los embeddings y los perfiles fuera del repositorio. Verificar que la subida no incluya `.venv`, credenciales o copias privadas. Revisar las atribuciones y licencias de la base derivada antes de redistribuirla.
4. Revisar la documentación final y entregar los enlaces de ambos repositorios en el campus virtual. La publicación no equivale a la entrega oficial.

No se afirma una reproducción integral de las evaluaciones originales. El repositorio público contiene código y resultados agregados; la ejecución completa depende de las copias privadas autorizadas. La publicación está verificada; la entrega oficial en el campus permanece pendiente.

## Revisión de relevancia posterior

El 2 de diciembre se publicó el control anterior (commit `6e0280a`), con árbol de trabajo limpio según la terminal del autor. Después, se recogieron 43 valoraciones humanas de 44 y se recalcularon las métricas sobre Q2–Q5 y cuatro escenarios de sensibilidad para Q1. El acuerdo exacto fue 25/43 y el binario 32/43. Se mantienen los resultados históricos y se incorpora una comparación separada. No se modifican motores ni interfaz. La revisión del autor no es ciega ni independiente.
