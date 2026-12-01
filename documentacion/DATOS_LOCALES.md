# Datos locales y publicación

Estos artefactos se mantienen fuera del repositorio por precaución con derechos de terceros. La aplicación busca:

```
datos_privados/
  catalogo_animes.json
  perfiles_semanticos.npz
  metadata_animes.json
  fragmentos_semanticos.json
  embeddings_fragmentos.npy
  registro_fuentes.csv
  metricas_modelos.csv
  comparacion_modalidades.png
  mapa_calor_animes.png
  evaluacion_modelos.png
  enriquecimiento_500/catalogo_enriquecido_500.json
```

Los nueve primeros archivos y las visualizaciones se encuentran en la copia local de V1/V2; el JSON de enriquecimiento se generó en el último experimento local. El corpus inicial y los SRT también se mantienen aparte. Se puede copiar al directorio privado la tabla de métricas, el registro de fuentes y las tres figuras desde las carpetas públicas correspondientes.

Fuente del catálogo: https://github.com/manami-project/anime-offline-database/releases/download/2026-27/anime-offline-database-minified.json . El archivo `catalogo_animes.json` es la transformación local del catálogo, no necesariamente el JSON original de esa URL. Se debe conservar el procedimiento de transformación en el notebook.

La ejecución completa depende de los artefactos privados y del notebook consolidado incluido en la raíz del repositorio. La evaluación numérica de la extensión sí puede recalcularse desde los CSV incluidos. No se deben incluir credenciales, corpus original, archivos SRT, fragmentos o perfiles derivados sin revisar permisos y atribuciones. Se deben inspeccionar las salidas incrustadas del notebook antes de publicar.


## Ejecutar el notebook sin repetir extracciones

Descomprimir el ZIP privado original del corpus dentro de `datos_privados/` (deben quedar `corpus_multimodal.json`, `catalogo_animes.json`, `registro_descargas.csv` y A02.srt a A09.srt directamente en esa carpeta). Conservar también los artefactos de V1 enumerados arriba y el JSON narrativo de la carpeta V2. Instalar `requirements.txt` y `requirements_notebook.txt`. Abrir `02_Proyecto2_Anime_Finder_IA_consolidado.ipynb` desde la raíz del repositorio, con `DESCARGAR=False`, `PRUEBAS_EXPLORATORIAS=False`, `REGENERAR_VECTORES=False` y `EJECUTAR_CONSULTA=False`. Los resultados temáticos se pueden reproducir sin acceder a la red. Las nuevas exportaciones permanecen privadas.

La regeneración opcional de vectores usa los fragmentos y metadatos históricos guardados y escribe nuevos archivos separados. No se ha ejecutado con el modelo real durante la revisión. Los juicios originales de M1–M3 no están en las copias disponibles.
