# Anime Finder IA

**Trabajo Final de Máster — Data Science con IA | Proyecto 2: Resumen multimodal de investigación**

## 1. Motivación y objetivo

Elegí el anime para este segundo proyecto porque es un tema que me interesa de verdad y quería aprovecharlo para practicar lo aprendido en Data Science. Cuando busco una serie, muchas veces no me basta con saber que es de acción, romance o fantasía: también quiero encontrar una historia que tenga cierto tipo de personajes, relaciones o evolución. Me pregunté si un buscador podía entender mejor esas preferencias utilizando información narrativa, en vez de depender únicamente de etiquetas.

Para mantener el enfoque académico del TFM, planteé primero una **investigación multimodal**: estudiar qué información aportan los textos escritos y las transcripciones de contenido hablado sobre los animes. Después utilicé lo aprendido para construir un buscador semántico y compararlo con una referencia basada en metadatos. Más adelante abrí una línea experimental aparte con argumentos enciclopédicos. El objetivo no es demostrar que el buscador recomienda perfectamente todo el catálogo, sino comprobar qué aporta cada fuente de información y reconocer dónde todavía falla.

La pregunta principal es si la combinación de fuentes documentales y audiovisuales permite identificar patrones temáticos complementarios. Como aplicación práctica se construye un prototipo local de búsqueda semántica y se compara con una referencia basada en metadatos. Una extensión independiente analiza la incorporación de argumentos enciclopédicos a una muestra mayor. La finalidad es académica: no se pretende medir popularidad, satisfacción de usuarios reales ni recomendar con precisión validada todo el catálogo.

## 2. Datos y extracción

Necesitaba dos modalidades de información y escogí **24 documentos**: **16 escritos** (cuatro artículos académicos de *Journal of Anime and Manga Studies* y doce artículos de Wikipedia) y **ocho transcripciones** de episodios del podcast *Anime Brain Freeze*. Los SRT ya contenían el habla transcrita; no desarrollé un reconocedor de voz. Guardé la procedencia en el [registro de fuentes](resultados/registro_fuentes.csv). En total trabajé con **223.194 palabras**: 76.772 de textos escritos y 146.422 de transcripciones.

Para conectar la investigación con una aplicación de búsqueda necesitaba también títulos y metadatos. Utilicé una instantánea 2026-27 de [Anime Offline Database](https://github.com/manami-project/anime-offline-database), con **41.537 registros**. Contiene títulos, alias, identificadores, etiquetas, formato, episodios, estado, temporada, año y puntuaciones, pero no argumentos completos. Este catálogo es un recurso auxiliar: no lo cuento entre los 24 documentos del corpus de investigación.

No todas las fuentes se podían tratar igual. Los PDF académicos requerían extracción de texto y revisión para no confundir referencias bibliográficas con contenido; Wikipedia se consultó mediante API; y los SRT conservaron referencias temporales que ayudan a localizar fragmentos. La información hablada aporta otra perspectiva, pero también anuncios, muletillas y conversaciones fuera de tema. Además, una transcripción no permite afirmar que haya analizado las imágenes o el sonido del vídeo: en este proyecto trabajé con el texto transcrito.

Tuve problemas desde la recopilación. El acceso a Anime Feminist estaba bloqueado y no incorporé sus documentos. También fallaron los intentos de conexión con Jikan, así que cambié de estrategia y utilicé el catálogo abierto descargado. Preferí dejar constancia de estos intentos y buscar alternativas en vez de presentar la extracción como si todo hubiese salido a la primera. Sé que las fuentes elegidas son una muestra intencional y no representan todo el mundo del anime.

## 3. Cómo preparé los documentos y mejoré los resúmenes

Una vez reunidas las fuentes, tuve que conseguir que artículos, páginas enciclopédicas y transcripciones pudieran analizarse de forma comparable. Unifiqué los campos básicos —identificador, modalidad, medio, título, autor, idioma, URL y texto— y conservé los recuentos de palabras y metadatos de procedencia cuando estaban disponibles. Revisé campos obligatorios y duplicados. Para una comparación por obras seleccioné **11 animes**, con **11 registros escritos y 15 segmentos audiovisuales**: 26 registros y 59.584 palabras. La segmentación por marcas de tiempo ayudó a separar temas, aunque no evita completamente que se mezclen conversaciones sobre varias series.

El primer intento de resumen fue extractivo: utilicé TF-IDF y seleccioné fragmentos representativos de cada documento. El resultado rondaba las **7.200 palabras**, pero al revisarlo encontré referencias bibliográficas de PDF, información comercial y anuncios o conversaciones ajenas al anime analizado. Aquello me hizo cambiar las reglas según el tipo de fuente: para artículos académicos prioricé sus apartados relevantes; para Wikipedia, introducción y argumento; para SRT, fragmentos temáticos distribuidos y filtrado de promociones.

La bitácora conserva una síntesis histórica mejorada de **6.542 palabras**, pero no se recuperaron su exportación y código exactos en el notebook consolidado. Para no fingir que había reproducido ese resultado, dejé una reconstrucción documentada: **7.200 palabras** con el método base y **6.730** con el adaptado, una reducción del **96,98 %** respecto al corpus y sin documentos vacíos en la comprobación local. La síntesis global final es interpretativa y contó con asistencia de IA; no la presento como revisión sistemática ni como generación completamente automática.

### Síntesis global de la investigación

Al comparar las fuentes vi que no contaban exactamente lo mismo. Los textos escritos tendían a concentrarse en argumentos, personajes y relaciones, mientras que los podcasts hablaban más de la experiencia de ver las series, el humor, la animación o el romance. Eso me interesó porque una recomendación narrativa puede necesitar ambas perspectivas. Es una observación de **esta muestra y estos medios**: no demuestra lo que prefieren todos los espectadores.

En las obras seleccionadas aparecieron perfiles distintos: la fantasía destacó en *Frieren* y *Dandadan*, el compañerismo en *Spy × Family* y la acción en *Kaiju No. 8*. Los artículos académicos, por su parte, aportaron contexto sobre puesta en escena, comunidades de fans y otros temas culturales. No mezclé automáticamente ese contexto con los recuentos temáticos de las once obras, porque responden a niveles de análisis diferentes.

Mi conclusión de esta primera fase fue que combinar fuentes puede enriquecer cómo describimos una serie, pero hay que comprobar por separado si esa información realmente ayuda a recuperarla en una búsqueda. Contar palabras o calcular similitudes entre textos no equivale a medir calidad artística, satisfacción de espectadores ni sentimientos positivos.

## 4. Análisis temático y visualizaciones

Para pasar de las impresiones a resultados medibles, trabajé con TF-IDF y un vocabulario temático que fui afinando con palabras vacías específicas. Organicé los términos en diez categorías: acción, animación, compañerismo, emoción, evolución, fantasía, humor, misterio, narrativa y romance. Normalicé las menciones por **1.000 palabras** y equilibré la contribución de fuentes y modalidades dentro de cada anime. Así evitaba que una transcripción larga pesara más simplemente por tener muchas palabras.

![Comparación temática entre modalidades](visualizaciones/comparacion_modalidades.png)

**Figura 1.** Esta comparación fue útil para comprobar que las modalidades destacaban temas distintos. En la muestra escrita aparecieron más menciones relativas a compañerismo (**4,92 frente a 1,00 por 1.000 palabras**) y fantasía (**3,75 frente a 1,65**); en las transcripciones destacaron humor (**0,19 frente a 1,18**, textos frente a transcripciones) y animación (**0,43 frente a 0,94**). Son recuentos dependientes de mis categorías y de la selección de documentos.

![Mapa de calor de perfiles temáticos](visualizaciones/mapa_calor_animes.png)

**Figura 2.** El mapa de calor me ayudó a comparar obras: destaca el compañerismo en *Spy × Family* (**11,68**), la fantasía en *Frieren* (**10,50**) y la acción en *Kaiju No. 8* (**8,84**). Esos valores son menciones normalizadas, no notas de calidad. La ausencia de una palabra en un documento no demuestra que la historia carezca de ese tema.

## 5. Modelado semántico multimodal

Después quise comprobar si un modelo semántico podía recuperar animes a partir de descripciones en lenguaje natural, incluso cuando la consulta estuviera en español y las fuentes en inglés. Utilicé `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, que produce vectores de **384 dimensiones**. Tuve que dividir los textos según el límite real de **128 tokens** del modelo para evitar que se perdiera información al truncar entradas largas. Con la muestra académica generé **890 embeddings** de fragmentos y construí perfiles normalizados por fuente y modalidad. La comparación se hace con similitud coseno.

Para no atribuir cualquier mejora a la IA sin comprobarla, comparé tres versiones con pesos definidos de antemano:

| Modelo | Metadatos | Texto escrito | Transcripción |
|---|---:|---:|---:|
| M1 | 100 % | 0 % | 0 % |
| M2 | 50 % | 50 % | 0 % |
| M3 | 50 % | 25 % | 25 % |

Cada modelo suma similitudes ponderadas por modalidad; su puntuación **no es una probabilidad de que al usuario le guste un anime**. Al revisar el proceso descubrí además que algunos metadatos se truncaban. Corregí el problema separándolos en fragmentos y combinándolos antes de repetir la evaluación. M3 permite comprobar específicamente qué aporta incluir transcripciones, en lugar de limitarse a texto escrito y metadatos.

### Evaluación académica

Para evaluar la búsqueda preparé **15 consultas** sobre **11 obras** y una escala de relevancia de 0 a 3. Utilicé Hit@k, Precision@k, MRR y NDCG@3 porque necesitaba saber no solo si aparecía algún resultado útil, sino también en qué posición y con qué relevancia. Conservé los resultados históricos en [metricas_modelos.csv](resultados/metricas_modelos.csv). La reconstrucción de los perfiles a partir de **890 vectores guardados** se comprobó con diferencias máximas inferiores a **3 × 10⁻⁸**. Sin embargo, faltan las 15 consultas y sus juicios originales en el notebook recibido: por eso **no afirmo haber recalculado todas las métricas académicas desde cero**. Se conserva el código de ranking y una alternativa para regenerar embeddings.

| Modelo | Hit@1 | Hit@3 | Precision@3 | MRR | NDCG@3 |
|---|---:|---:|---:|---:|---:|
| M1 | 0,6000 | 0,8667 | 0,4444 | 0,7574 | 0,6640 |
| M2 | 0,9333 | 1,0000 | 0,4667 | 0,9556 | 0,8090 |
| M3 | 0,9333 | 1,0000 | 0,5111 | 0,9667 | 0,8819 |

![Evaluación de los tres modelos académicos](visualizaciones/evaluacion_modelos.png)

**Figura 3.** En esta comparación, **M3** alcanzó el mejor NDCG@3 (**0,8819**), frente a **0,6640** de M1 y **0,8090** de M2: mejoras aproximadas del **32,8 %** y del **9,0 %**, respectivamente. Me pareció una señal interesante sobre el valor de las transcripciones, pero es una prueba exploratoria con pocas obras, consultas diseñadas para el dominio y relevancia no validada independientemente. No permite asegurar que el buscador vaya a funcionar así en los 41.537 registros.

## 6. Ampliar el buscador: mi experimento con argumentos narrativos

El experimento académico se centraba en once obras y eso era suficiente para comparar modalidades, pero muy limitado para enseñar un buscador de anime. Para explorar qué pasaría con una cobertura mayor, preparé **una extensión independiente** que recupera argumentos desde Wikidata y Wikipedia. Dejé separados los resultados académicos M1–M3 para no mezclarlos con este nuevo experimento.

| Experimento | Candidatos | Resultado |
|---|---:|---|
| Piloto 1 | 100 | 45 textos pendientes; solo 7 con argumento extraído |
| Piloto 2 | 100 originales, 64 elegibles | 57 propuestas narrativas, 41 artículos únicos |
| Ampliación | 164 procesados de 500 previstos | 148 argumentos recuperados; 145 preselecciones |

La primera búsqueda por identificadores MAL (propiedad P4086) no siempre daba argumentos útiles y a veces asociaba páginas de temporadas distintas. Cambié el procedimiento para buscar también por títulos y alias, seguir redirecciones, excluir obras no estrenadas y anexos, y pedir un mínimo de **50 palabras de argumento**. Preparé el guardado progresivo para poder continuar tras fallos: un error **HTTP 502 de Wikidata** interrumpió la ampliación, pero no obligó a empezar de cero. El ensayo publicado en este README documenta **164 candidatos procesados**, con **145 preselecciones** y **100 QID** distintos. Más adelante seguí trabajando localmente hasta completar la revisión automática de **500 candidatos**. Esa ampliación posterior se utiliza en la demostración del buscador cuando está disponible su archivo privado, pero **no forma parte de la evaluación publicada sobre los 164 candidatos**. No reutilizo las métricas de aquella prueba como si hubieran sido calculadas sobre los 500. Excluí tres asociaciones cinematográficas incorrectas y 16 registros sin argumento. Las preselecciones todavía necesitan revisión narrativa por temporada; no las considero una validación definitiva.

Para probar la utilidad de esos argumentos combiné **65 % de similitud narrativa**, **35 % de similitud entre etiquetas** y una bonificación temática de hasta **0,12**. Dejé también una referencia que solo utiliza etiquetas. La deduplicación se hace por QID, no por franquicia completa, así que pueden aparecer varias temporadas de una misma serie. Los pesos fueron heurísticos y no los presento como una optimización definitiva.

Probé cinco consultas, comparando los primeros cinco resultados de ambos métodos sobre la misma muestra. La unión dio **44 pares consulta–QID**, inicialmente valorados con asistencia de IA y después contrastados con mi revisión. Consideré relevantes las notas desde 2 sobre 3; para NDCG ideal utilicé la unión de los top 5, no el universo completo. Estas cifras son una aproximación exploratoria y no deben confundirse con la evaluación M1–M3.

| Métrica | Solo etiquetas | Narrativa + etiquetas |
|---|---:|---:|
| Precision@3 | 0,2000 | 0,4000 |
| Hit@3 | 0,6000 | 0,8000 |
| MRR@5 | 0,5167 | 0,7000 |
| NDCG@3 | 0,4880 | 0,6864 |

![Comparación del recomendador narrativo](visualizaciones/comparacion_narrativa_v2.png)

**Figura 4.** La combinación de argumentos y etiquetas mejoró el NDCG@3 medio aproximadamente un **40,65 %** en estas cinco consultas. Pero también encontré fallos claros: la petición de un anime sobre un apocalipsis zombi seguía sin buenos resultados, el harem inverso se interpretaba mal y algunas franquicias repetían temporadas. Los [juicios y justificaciones](evaluacion_final/evaluacion_narrativa_valorada.csv), el [detalle](evaluacion_final/metricas_narrativa_por_consulta.csv) y las [conclusiones](evaluacion_final/RESULTADOS_Y_BITACORA.md) documentan esas dificultades. Este ensayo no se puede comparar directamente con M1–M3.

### Revisión posterior de relevancia por el autor (2 de diciembre de 2026)

Más tarde hice una revisión adicional de relevancia: valoré **43 de los 44 pares consulta–QID**; Gintama en Q1 quedó sin nota. El acuerdo exacto con los juicios propuestos por IA fue del **58,14 %** y el acuerdo binario del **74,42 %**. No borré las notas previas: mantuve ambos conjuntos separados. Al recalcular sobre las cuatro consultas completas Q2–Q5 obtuve los siguientes resultados:

| Métrica | Solo etiquetas | Narrativa + etiquetas |
|---|---:|---:|
| Precision@3 | 0,2500 | 0,5833 |
| Hit@3 | 0,5000 | 0,7500 |
| MRR@5 | 0,4375 | 0,6250 |
| NDCG@3 | 0,3905 | 0,6644 |

En [REVISION_HUMANA.md](evaluacion_final/REVISION_HUMANA.md) dejé tanto la comparación con notas asistidas por IA como un análisis de sensibilidad para la quinta consulta con la nota desconocida. Aunque la ventaja narrativa se mantiene, el caso zombi sigue fallando y hay desacuerdos de criterio importantes en Q1 y Q2. Esta revisión fue mía y conocía el sistema; no es una evaluación ciega ni independiente. Prefiero mostrar esa limitación antes que inventar la nota que falta.

## 7. Cómo se conectan las partes del sistema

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

Este diagrama separa las dos partes que fui construyendo: primero la investigación de textos y transcripciones, con sus resúmenes, visualizaciones y perfiles semánticos; después, como extensión, la búsqueda apoyada en argumentos enciclopédicos. Ambas llegan a Streamlit, pero no mezclo sus métricas porque responden a experimentos diferentes.

## 8. Ejecución y reproducción

He ejecutado la aplicación localmente en Windows con un entorno virtual y el modelo semántico en CPU. Para instalarla en otro equipo se pueden seguir estos pasos; si también se va a ejecutar el notebook, hacen falta las dependencias de `requirements_notebook.txt`:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**Qué se puede reproducir y qué no.** El repositorio público contiene código, métricas agregadas y figuras, pero no distribuye los documentos completos, los SRT ni los vectores y textos privados. Para ejecutar la aplicación con toda su información hacen falta los archivos locales descritos en [DATOS_LOCALES.md](documentacion/DATOS_LOCALES.md). No hay una descarga pública de ese material y el modelo semántico puede necesitar conexión en el primer uso. El [notebook consolidado](02_Proyecto2_Anime_Finder_IA_consolidado.ipynb) permite revisar la metodología y parte del análisis local. No volví a ejecutar todas las peticiones de red ni la generación de embeddings con el modelo real durante la consolidación. Tampoco puedo reproducir completamente M1–M3 sin los juicios originales. He mantenido esa distinción en vez de presentar la ejecución como totalmente autónoma.

En la aplicación prioricé **Buscador IA** para que se pudiera utilizar sin leer primero la metodología. Organicé cuatro apartados en un **menú horizontal superior**: Buscador IA, Laboratorio IA, Investigación y Sobre el proyecto. Añadí una ilustración anime de fondo en la portada, porque quería que el tema se reconociera inmediatamente. Los resultados se muestran con portadas y fichas oscuras, de forma parecida a un catálogo de anime; el orden sigue dependiendo de cada motor y no de la nota de popularidad. Conservé **Laboratorio IA** para comparar M1/M2/M3, **Investigación** para consultar el análisis documental y las cuatro visualizaciones públicas, y **Sobre el proyecto** para explicar la metodología. El buscador puede utilizar argumentos y etiquetas cuando tengo disponibles los datos narrativos locales, además de permitir búsqueda semántica y literal. **Los cambios de apariencia no modifican los pesos, modelos, juicios ni métricas académicas**. Por ejemplo, la consulta «Quiero un anime romántico donde varias chicas estén enamoradas del protagonista» situó *Monogatari Series: Second Season* y *Bakemonogatari* entre los primeros resultados. Es útil como demostración, aunque evidencia también la necesidad de agrupar franquicias y temporadas.

La evaluación de la extensión sí puede recalcularse con los CSV de juicios publicados, sin descargar el modelo ni consultar APIs:

```powershell
.\.venv\Scripts\python.exe evaluacion_final\calcular_metricas_narrativa.py
```

Si se dispone de los datos locales y del modelo, `python evaluar_narrativa.py` permite regenerar rankings. Los scripts `enriquecer_catalogo.py`, `enriquecer_catalogo_v2.py` y `enriquecer_catalogo_500.py` documentan los distintos intentos de extracción y necesitan acceso autorizado a sus fuentes. No hace falta relanzarlos para revisar los resultados públicos. La ampliación local posterior llegó a 500 candidatos procesados, pero sus archivos de enriquecimiento permanecen en `datos_privados/` y sus correspondencias narrativas son preliminares. No presento esa fase como una nueva evaluación de relevancia: el apartado 6 conserva los resultados publicados del ensayo previo de 164 candidatos. Si otra persona clona únicamente GitHub, puede consultar los resultados y gráficos de investigación, pero el buscador completo necesita los datos privados indicados en el inventario.

## 9. Derechos, ética y alcance

No quise convertir una fuente accesible por Internet en un permiso de redistribución sin más. El catálogo procede de Anime Offline Database y está sujeto a condiciones ODbL/DbCL; antes de publicar una base derivada habría que revisar las obligaciones de esa licencia. Wikipedia requiere atribución y cumplimiento de la licencia aplicable; los datos estructurados de Wikidata son CC0. Los artículos académicos y las transcripciones tienen sus propias condiciones. Por eso no incorporé al repositorio público corpus completos, SRT, embeddings derivados ni resúmenes extractivos extensos sin revisión de permisos. Sí publiqué código, procedencia y resultados agregados. Las portadas se cargan desde servidores externos al ejecutar la aplicación local. El filtrado de etiquetas de contenido adulto tampoco garantiza que cualquier resultado sea apto para todas las edades.

## 10. Conclusiones y trabajo futuro

Al terminar esta investigación confirmé que la información escrita y la hablada aportan enfoques distintos sobre las obras. La síntesis adaptada redujo considerablemente el contenido, pero no tengo una evaluación independiente de su fidelidad semántica. En la comparación académica, añadir textos y transcripciones mejoró las métricas de ranking respecto a los metadatos; en otra prueba separada, los argumentos enriquecieron los resultados de búsqueda. Me parece prometedor, aunque no sería riguroso decir que he demostrado una mejora general para todo el catálogo.

También aprendí que la cantidad de datos no resuelve por sí sola el problema. Mis fuentes son intencionales y desiguales; muchos podcasts proceden del mismo medio; las transcripciones pueden mezclar temas; las categorías dependen del vocabulario elegido; y las evaluaciones necesitan juicios de relevancia más amplios e independientes. Si continuara, trabajaría primero en mejorar la identificación de franquicias y temporadas, separar mejor casos como el harem inverso, tratar consultas sin resultados adecuados y medir la satisfacción con usuarios reales. Por ahora he preferido dejar un experimento académico trazable antes que presentar Anime Finder IA como un producto terminado.


## 11. Verificación de la entrega

Para comprobar qué parte del trabajo se ha ejecutado y qué parte depende de resultados históricos o archivos privados, dejo el [control de preentrega](documentacion/CONTROL_PREENTREGA.md). El notebook está en la raíz y los datos privados se mantienen fuera del repositorio. Publicar el código en GitHub no equivale por sí solo a confirmar la entrega en el campus virtual.