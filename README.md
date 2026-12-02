# Anime Finder IA

**Trabajo Final de Máster — Data Science con IA | Proyecto 2: Resumen multimodal de investigación**

## 1. Motivación y objetivo

Los catálogos de anime suelen describir las obras mediante géneros, etiquetas y puntuaciones. Estas variables son útiles para localizar títulos, pero no siempre explican los temas narrativos, los personajes o las experiencias que busca un espectador. Este trabajo investiga qué información aportan las fuentes escritas y las transcripciones de contenido hablado, cómo sintetizar esa información y en qué medida puede utilizarse para recuperar obras relevantes mediante consultas en lenguaje natural.

La pregunta principal es si la combinación de fuentes documentales y audiovisuales permite identificar patrones temáticos complementarios. Como aplicación práctica se construye un prototipo local de búsqueda semántica y se compara con una referencia basada en metadatos. Una extensión independiente analiza la incorporación de argumentos enciclopédicos a una muestra mayor. La finalidad es académica: no se pretende medir popularidad, satisfacción de usuarios reales ni recomendar con precisión validada todo el catálogo.

## 2. Datos y extracción

El corpus de investigación contiene 24 documentos: 16 escritos (4 artículos académicos de *Journal of Anime and Manga Studies* y 12 artículos de Wikipedia) y 8 transcripciones de episodios del podcast *Anime Brain Freeze*. Los archivos SRT son transcripciones preexistentes de habla real; no se ha entrenado un sistema de reconocimiento de voz. El [registro de fuentes](resultados/registro_fuentes.csv) identifica los documentos y sus URL. El corpus contiene 223.194 palabras según el recuento almacenado durante la preparación: 76.772 escritas y 146.422 audiovisuales.

El catálogo auxiliar procede de [Anime Offline Database](https://github.com/manami-project/anime-offline-database), instantánea 2026-27. Contiene 41.537 registros con títulos, alias, identificadores, etiquetas, formato, episodios, estado, temporada, año y puntuaciones. No incluye argumentos completos. El catálogo no se contabiliza como parte de los 24 documentos de investigación.

La extracción combina descarga de PDF y extracción de texto, acceso a Wikipedia mediante API y descarga de transcripciones SRT. Los PDF ofrecen investigación especializada pero pueden mezclar referencias bibliográficas y texto principal; las APIs facilitan una estructura y trazabilidad más estables, aunque dependen de la cobertura y disponibilidad del servicio; los SRT aportan comentarios de contenido hablado y marcas temporales, pero contienen muletillas, anuncios y posibles errores de transcripción. No equivalen a una interpretación de las imágenes o del sonido.

Durante la búsqueda de fuentes, el acceso a Anime Feminist fue bloqueado y no se incorporaron sus documentos. La prueba con Jikan también falló por conectividad. Se mantuvo la evidencia de los intentos y se seleccionaron fuentes alternativas en lugar de eludir las restricciones. El catálogo abierto permitió continuar sin depender de Jikan. La selección de documentos es intencional y no representativa de todo el sector.

## 3. Preparación y síntesis

Se unificaron los documentos en un esquema con identificador de fuente, modalidad, tipo, medio, título, autor, idioma, URL, texto, recuento de caracteres y palabras, y, cuando estaba disponible, información de revisión, licencia y obra. Se verificaron los campos obligatorios y se controlaron los duplicados. Para el análisis por anime se seleccionaron 11 obras comparables, con 11 registros escritos y 15 segmentos audiovisuales: 26 registros y 59.584 palabras. La delimitación por marcas de tiempo reduce la contaminación entre obras, pero no la elimina por completo.

La primera estrategia de resumen fue extractiva, con TF-IDF y selección de fragmentos próximos al centroide documental. Produjo aproximadamente 7.200 palabras y mostró problemas concretos: referencias bibliográficas en los PDF, información comercial en artículos y anuncios o conversaciones ajenas al tema en podcasts. El segundo enfoque adaptó la extracción al tipo de fuente: resumen académico, introducción y argumento enciclopédico, y selección temática distribuida de fragmentos de transcripciones, con filtrado de promociones. La bitácora registra una síntesis mejorada de 6.542 palabras, pero su exportación y código original no se recuperaron en el notebook recibido. El notebook consolidado contiene una reconstrucción explícita del método: 7.200 palabras con el enfoque base y 6.730 con el adaptado (reducción del 96,98 % respecto al corpus), ambos sin documentos vacíos, comprobados en una ejecución local. Los nuevos parámetros limitan la extensión por tipo documental; no se presentan como una reproducción exacta de la síntesis histórica. Se mantuvo una síntesis global interpretativa con asistencia de IA, en lugar de presentarla como una generación completamente automática o una revisión sistemática.

### Síntesis global de la investigación

Las fuentes escritas y audiovisuales ofrecen perspectivas complementarias. Las primeras tienden a concentrar descripciones del argumento, relaciones entre personajes y elementos del mundo narrativo. Los podcasts introducen conversaciones sobre la experiencia de visionado, con mayor presencia relativa de humor, animación y romance en el conjunto comparado. Esta diferencia refleja el género documental y los intereses de las fuentes seleccionadas; no demuestra que los espectadores valoren más unos temas que otros.

El anime aparece como un medio donde conviven la acción, la fantasía, la evolución de personajes y los vínculos interpersonales. En la muestra, la fantasía caracteriza especialmente a Frieren y Dandadan, mientras que el compañerismo destaca en Spy × Family y la acción en Kaiju No. 8. Los artículos académicos amplían la perspectiva hacia la puesta en escena, las comunidades de aficionados, la circulación de franquicias y la dimensión existencial de las historias. Estas líneas contextualizan el dominio, pero no se mezclan automáticamente con los recuentos temáticos de las 11 obras.

El contraste entre modalidades permite enriquecer la descripción de una obra sin reducirla únicamente a sus etiquetas. La utilidad para recomendar se comprueba por separado mediante una evaluación exploratoria de rankings. Ni la frecuencia de términos ni la similitud vectorial constituyen una medida directa de calidad artística o sentimiento positivo.

## 4. Análisis temático y visualizaciones

Se aplicó TF-IDF a los registros de la muestra comparativa y se refinó el vocabulario con palabras vacías específicas y ponderación sublineal. El análisis léxico usa diez categorías: acción, animación, compañerismo, emoción, evolución, fantasía, humor, misterio, narrativa y romance. Las menciones se normalizan por 1.000 palabras y se equilibran las fuentes y modalidades dentro de cada anime. Esta normalización evita equiparar volumen de texto con importancia temática.

![Comparación temática entre modalidades](visualizaciones/comparacion_modalidades.png)

**Figura 1.** La comparación permite identificar diferencias relativas de cobertura temática. Por ejemplo, las medias de compañerismo (4,92 frente a 1,00 menciones por 1.000 palabras) y fantasía (3,75 frente a 1,65) son superiores en los textos escritos, mientras que humor (0,19 frente a 1,18) y animación (0,43 frente a 0,94) son superiores en las transcripciones. Son resultados descriptivos de la muestra y del diccionario elegido.

![Mapa de calor de perfiles temáticos](visualizaciones/mapa_calor_animes.png)

**Figura 2.** El mapa de calor compara obras y categorías temáticas con ponderación equilibrada de modalidades. Permite distinguir perfiles, como el compañerismo en Spy × Family (11,68), la fantasía en Frieren (10,50) y la acción en Kaiju No. 8 (8,84). Las cifras expresan menciones normalizadas, no puntuaciones de calidad. La ausencia de una palabra clave no prueba la ausencia de un tema.

## 5. Modelado semántico multimodal

Se utilizó `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, un codificador multilingüe de 384 dimensiones, apropiado para comparar consultas en español con fuentes en inglés. La preparación divide los textos por el límite real de tokens del modelo (128), evitando perder contenido por truncamiento. Se generaron 890 embeddings de fragmentos para la muestra académica. Los vectores se agregan en perfiles normalizados; las fuentes reciben el mismo peso dentro de su modalidad. Las consultas se comparan por similitud coseno.

Se diseñaron tres variantes con pesos explícitos y fijos:

| Modelo | Metadatos | Texto escrito | Transcripción |
|---|---:|---:|---:|
| M1 | 100 % | 0 % | 0 % |
| M2 | 50 % | 50 % | 0 % |
| M3 | 50 % | 25 % | 25 % |

La puntuación final es la suma ponderada de las similitudes de cada modalidad; no es una probabilidad de acierto. En el desarrollo se detectó truncamiento de metadatos y se corrigió dividiendo y promediando fragmentos antes de ejecutar la evaluación. M3 permite estudiar si las transcripciones aportan información adicional al texto.

### Evaluación académica

Se definieron 15 consultas y una escala de relevancia 0–3, con umbral binario ≥2. Los tres métodos se compararon sobre las mismas 11 obras y consultas. Hit@k mide si hay al menos un resultado relevante entre los primeros k; Precision@k mide su proporción; MRR mide la posición recíproca del primer relevante; NDCG@3 considera relevancia graduada y orden. Los resultados históricos se conservan en [metricas_modelos.csv](resultados/metricas_modelos.csv). Se verificó la reconstrucción de los perfiles de texto y audio a partir de los 890 vectores guardados (diferencia absoluta máxima inferior a 3 × 10⁻⁸). El notebook recibido no contiene las 15 consultas y sus juicios originales ni todas las celdas de generación de perfiles; por tanto, estas métricas se muestran como resultados históricos y no se afirma haberlas recalculado desde cero. El código de ranking y una alternativa explícita de regeneración de vectores están incluidos.

| Modelo | Hit@1 | Hit@3 | Precision@3 | MRR | NDCG@3 |
|---|---:|---:|---:|---:|---:|
| M1 | 0,6000 | 0,8667 | 0,4444 | 0,7574 | 0,6640 |
| M2 | 0,9333 | 1,0000 | 0,4667 | 0,9556 | 0,8090 |
| M3 | 0,9333 | 1,0000 | 0,5111 | 0,9667 | 0,8819 |

![Evaluación de los tres modelos académicos](visualizaciones/evaluacion_modelos.png)

**Figura 3.** M3 presenta el mayor NDCG@3 en la prueba (aproximadamente +32,8 % respecto a M1 y +9,0 % respecto a M2). La comparación apoya la utilidad potencial de incorporar transcripciones, pero es exploratoria: muestra pequeña, consultas diseñadas para el dominio y relevancia no evaluada de forma independiente. No se puede extrapolar al catálogo completo ni afirmar significación estadística. M3 se utiliza como modelo predeterminado del prototipo académico.

## 6. Extensión experimental: enriquecimiento narrativo

La aplicación original recomienda solo las 11 obras estudiadas. Para reducir esta limitación se diseñó una ampliación independiente mediante Wikidata y Wikipedia. Se conservaron los resultados de M1–M3 sin modificarlos.

| Experimento | Candidatos | Resultado |
|---|---:|---|
| Piloto 1 | 100 | 45 textos pendientes; solo 7 con argumento extraído |
| Piloto 2 | 100 originales, 64 elegibles | 57 propuestas narrativas, 41 artículos únicos |
| Ampliación | 164 procesados de 500 previstos | 148 argumentos recuperados; 145 preselecciones |

La primera extracción por identificadores MAL (propiedad P4086) no siempre encontraba artículos útiles y recuperaba anexos de temporadas. El segundo método añadió búsqueda por títulos y alias, redirecciones, exclusión de registros no estrenados según el catálogo, exclusión de anexos y mínimo de 50 palabras de argumento. El proceso guarda su progreso; un error HTTP 502 de Wikidata interrumpió la ampliación, que pudo continuar sin reiniciar. Se detuvo voluntariamente en 164 candidatos por restricciones de tiempo. Se excluyeron tres asociaciones cinematográficas incorrectas y 16 sin argumento. Las 145 preselecciones incluyen 105 textos distintos y 100 QID. El [registro de revisión](resultados/revision_narrativa.csv) conserva su trazabilidad y los motivos de exclusión. Las asociaciones restantes no equivalen a una validación exhaustiva por temporada.

El nuevo buscador calcula una puntuación experimental de 0,65 × coseno del argumento + 0,35 × similitud de etiquetas + bonificación temática (hasta 0,12). El control usa solo etiquetas con la misma bonificación. Se deduplica por QID, no por franquicia completa. Los pesos son heurísticos; se generan los vectores una vez por sesión.

La evaluación local ejecutó cinco consultas sobre la misma muestra, con los cinco primeros resultados de cada método. Los 44 pares consulta–QID de la unión recibieron juicios propuestos con asistencia de IA (evaluación histórica; contrastada después con las notas del autor). Se usó un umbral de relevancia ≥2 y NDCG ideal calculado sobre la unión de los top 5, no el universo completo. Las cifras son provisionales y corresponden a dichos juicios.

| Métrica | Solo etiquetas | Narrativa + etiquetas |
|---|---:|---:|
| Precision@3 | 0,2000 | 0,4000 |
| Hit@3 | 0,6000 | 0,8000 |
| MRR@5 | 0,5167 | 0,7000 |
| NDCG@3 | 0,4880 | 0,6864 |

![Comparación del recomendador narrativo](visualizaciones/comparacion_narrativa_v2.png)

**Figura 4.** La ampliación muestra una mejora media de NDCG@3 de aproximadamente el 40,65 % en estas cinco consultas. No obstante, ambos métodos fallan en recuperar resultados suficientemente relevantes para la consulta sobre un apocalipsis zombi. Persisten errores de harem inverso y redundancia entre temporadas. Véanse los [juicios y justificaciones](evaluacion_final/evaluacion_narrativa_valorada.csv), el [detalle](evaluacion_final/metricas_narrativa_por_consulta.csv) y las [conclusiones del experimento](evaluacion_final/RESULTADOS_Y_BITACORA.md). Esta evaluación adicional no debe compararse directamente con M1–M3 porque difieren las muestras y consultas.

### Revisión posterior de relevancia por el autor (2 de diciembre de 2026)

El autor valoró 43 de los 44 pares consulta–QID; Gintama en Q1 quedó sin nota. El acuerdo exacto con las notas asistidas por IA fue 58,14 % y el acuerdo binario (relevancia ≥2), 74,42 %. Se conservaron las notas originales y las del autor por separado. En las cuatro consultas completas (Q2–Q5), los resultados con las notas del autor fueron:

| Métrica | Solo etiquetas | Narrativa + etiquetas |
|---|---:|---:|
| Precision@3 | 0,2500 | 0,5833 |
| Hit@3 | 0,5000 | 0,7500 |
| MRR@5 | 0,4375 | 0,6250 |
| NDCG@3 | 0,3905 | 0,6644 |

La comparación con notas IA sobre esas mismas cuatro consultas y el análisis de sensibilidad de las cinco consultas (nota desconocida entre 0 y 3) se documentan en [revisión humana](evaluacion_final/REVISION_HUMANA.md). La ventaja narrativa se mantiene; el caso zombi sigue sin resultados relevantes. La revisión es exploratoria, no ciega ni independiente; Q1 y Q2 muestran discrepancias importantes de criterio. No sustituye la evaluación histórica ni permite afirmar una precisión general. Para reproducir esta comparación: `python evaluacion_final/comparar_revision_humana.py`.

## 7. Arquitectura del sistema

```mermaid
flowchart TD
  A[PDF académicos y Wikipedia] --> C[Extracción y limpieza]
  B[Transcripciones SRT] --> C
  C --> D[Corpus unificado y selección de segmentos]
  D --> E[Resumen documental y síntesis global]
  D --> F[TF-IDF y categorías temáticas]
  F --> G[Visualizaciones de contenido]
  H[Catálogo Anime Offline Database] --> I[Perfiles semánticos M1 M2 M3]
  D --> I
  I --> J[Evaluación académica]
  H --> K[Wikidata y Wikipedia: argumentos]
  K --> L[Revisión y embeddings narrativos]
  H --> L
  L --> M[Evaluación adicional]
  I --> N[Streamlit local]
  G --> N
  L --> N
```

La fase académica analiza textos y transcripciones y produce síntesis, visualizaciones y perfiles semánticos. La ampliación narrativa es un flujo separado, que utiliza el catálogo y argumentos de Wikipedia. Streamlit permite explorar ambos resultados sin mezclar los experimentos.

## 8. Ejecución y reproducción

El código de aplicación se ejecutó localmente en Windows con un entorno virtual y el modelo semántico en CPU. Para instalar las dependencias de la aplicación (y, si se ejecutará el notebook, añadir `-r requirements_notebook.txt` a la instalación):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**Requisito de datos:** esta versión de código no incluye los documentos, textos, transcripciones ni vectores privados. Para ejecutar el prototipo completo se necesitan los artefactos generados por el notebook y las extracciones autorizadas, en `datos_privados/`, según [el inventario](documentacion/DATOS_LOCALES.md). No se proporciona una descarga pública de esos datos. El modelo puede requerir conexión en la primera ejecución. El [notebook consolidado](02_Proyecto2_Anime_Finder_IA_consolidado.ipynb) está incorporado. En modo local se ha ejecutado su análisis con la copia original, reproduciendo las dimensiones y resultados temáticos. La repetición de peticiones y la regeneración de embeddings con el modelo real no se han probado en la consolidación. Las métricas históricas M1–M3 no son totalmente reproducibles sin los juicios originales.

La interfaz revisada presenta **Buscador IA** como pantalla inicial, con el modo narrativa + etiquetas por defecto si existen argumentos locales; conserva el modo semántico de catálogo amplio y la búsqueda literal sin IA. **Laboratorio IA** mantiene M1/M2/M3 y sus explicaciones. **Investigación** muestra la síntesis global, fuentes, resultados y las cuatro visualizaciones desde archivos públicos, sin necesitar el corpus privado. **Sobre el proyecto** describe el flujo y las limitaciones. Este cambio de interfaz no altera los pesos, los modelos, los juicios ni las métricas de los experimentos. Como ejemplo, la consulta «Quiero un anime romántico donde varias chicas estén enamoradas del protagonista» situó Monogatari Series: Second Season y Bakemonogatari en las dos primeras posiciones narrativas. El resultado ilustra el funcionamiento y también la necesidad de deduplicar franquicias.

Los cálculos de la evaluación narrativa pueden reproducirse directamente a partir del CSV valorado, sin descargar el modelo ni consultar APIs:

```powershell
.\.venv\Scripts\python.exe evaluacion_final\calcular_metricas_narrativa.py
```

Para regenerar los rankings adicionales con los datos locales y el modelo: `python evaluar_narrativa.py`. Los scripts `enriquecer_catalogo.py`, `enriquecer_catalogo_v2.py` y `enriquecer_catalogo_500.py` conservan la evolución metodológica y requieren acceso autorizado a los servicios. No son necesarios para consultar los resultados ya obtenidos. La ampliación no se debe relanzar para completar la entrega.

## 9. Derechos, ética y alcance

El catálogo se atribuye al proyecto Anime Offline Database y está sujeto a sus condiciones ODbL/DbCL; antes de redistribuir una base derivada se deben comprobar sus obligaciones. Los textos de Wikipedia requieren atribución, referencia a la revisión y cumplimiento de la licencia aplicable; Wikidata proporciona datos estructurados CC0. Los artículos académicos y las transcripciones tienen condiciones propias, y la posibilidad de acceder al contenido no equivale a permiso de redistribución. No se publican transcripciones ni corpus completos, embeddings derivados ni resúmenes extractivos extensos sin revisión de permisos. Se publican el código, los registros de procedencia y los resultados agregados. Las portadas se consultan desde servidores externos en la aplicación local. No se afirma que el filtrado de etiquetas de contenido adulto garantice aptitud para todos los públicos.

## 10. Conclusiones y trabajo futuro

El análisis de los 24 documentos muestra que las modalidades aportan enfoques distintos al estudiar las obras. La síntesis adaptada al tipo documental pretende evitar referencias bibliográficas y promociones; la reconstrucción reduce la extensión y conserva los 24 documentos, pero no se ha evaluado su fidelidad semántica con anotadores independientes. En la muestra académica, añadir texto y transcripciones mejora las métricas de ranking frente a la referencia de metadatos; en la ampliación, los argumentos mejoran el rendimiento medio de una comparación exploratoria separada. Los resultados son prometedores, no pruebas de eficacia general.

Las principales limitaciones son la selección intencional, el desequilibrio entre textos y transcripciones, la concentración de podcasts en un solo medio, los errores potenciales de segmentación, las limitaciones del diccionario temático, la falta de evaluación independiente y la cobertura narrativa desigual. Las futuras versiones deberían incorporar fuentes autorizadas más diversas, controlar correspondencias a nivel de franquicia y adaptación, separar harem inverso y otros matices, incorporar consultas sin resultados adecuados, evaluar con usuarios o anotadores independientes y ampliar progresivamente el catálogo narrativo. La decisión actual es priorizar una entrega académica trazable y no un producto comercial terminado.


## 11. Verificación de la entrega

Véase [control de entrega](documentacion/CONTROL_PREENTREGA.md), con la distinción entre resultados reproducidos, históricos y revisión humana exploratoria. El notebook se abre desde la raíz del repositorio. La carpeta privada se mantiene local y no se incluye en el ZIP de publicación.
