from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st
from catalogo_v2 import preparar_catalogo, vocabulario, filtros, literal, interpretar, ranking_semantico, FORMATOS, lista
from narrativa_v2 import cargar_propuestas, asociar_catalogo, calcular_vectores, ranking_narrativo
from motor import PESOS, MODALIDADES, NOMBRE_MODELO, cargar_perfiles, ordenar, buscar_catalogo

BASE = Path(__file__).resolve().parent
DATOS = BASE / "datos_privados"
ETIQUETAS = {"metadata": "Metadatos", "texto": "Texto escrito", "audiovisual": "Transcripciones"}
st.set_page_config(page_title="Anime Finder IA", page_icon="🔎", layout="wide")
st.markdown("""<style>
.block-container {max-width: 1280px; padding-top: 2rem;}
[data-testid="stSidebar"] {border-right: 1px solid #36324a;}
[data-testid="stMetric"] {padding: 0.6rem;}
</style>""", unsafe_allow_html=True)
st.title("Anime Finder IA")
st.caption("Descubre historias a tu medida · V2 · TFM de Data Science")

@st.cache_resource
def cargar_modelo():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(NOMBRE_MODELO, device="cpu")

@st.cache_data
def cargar_datos():
    animes, perfiles = cargar_perfiles(DATOS / "perfiles_semanticos.npz")
    metadata = pd.read_json(DATOS / "metadata_animes.json")
    if metadata["anime"].duplicated().any() or set(metadata["anime"]) != set(animes):
        raise ValueError("Los metadatos no coinciden con los perfiles.")
    return animes, perfiles, metadata.set_index("anime")

@st.cache_data
def cargar_evidencias():
    fragmentos = pd.read_json(DATOS / "fragmentos_semanticos.json")
    vectores = np.load(DATOS / "embeddings_fragmentos.npy", allow_pickle=False)
    if vectores.shape != (len(fragmentos), 384) or not np.isfinite(vectores).all():
        raise ValueError("Los fragmentos y sus vectores no coinciden.")
    if not np.allclose(np.linalg.norm(vectores, axis=1), 1, atol=1e-4):
        raise ValueError("Los vectores de fragmentos no están normalizados.")
    ruta_fuentes = DATOS / "registro_fuentes.csv"
    fuentes = pd.read_csv(ruta_fuentes).set_index("id_fuente") if ruta_fuentes.exists() else None
    return fragmentos, vectores, fuentes

@st.cache_data
def cargar_catalogo():
    return preparar_catalogo(pd.read_json(DATOS / "catalogo_animes.json"))

seccion = st.sidebar.radio("Navegación", ["Recomendador IA", "Explorar catálogo", "Resultados del TFM"])
st.sidebar.info("Prototipo local de investigación. No publicar los datos privados sin revisar los permisos.")

if seccion == "Recomendador IA":
    try:
        animes, perfiles, metadata = cargar_datos()
    except (OSError, ValueError, KeyError) as error:
        st.error(f"No se pudieron cargar los perfiles: {error}")
        st.stop()
    st.header("Encuentra tu próximo anime")
    st.caption(f"Recomendaciones semánticas sobre {len(animes)} series investigadas. Las puntuaciones no son porcentajes de compatibilidad.")
    with st.form("consulta_form"):
        consulta = st.text_area("¿Qué te gustaría ver?", placeholder="Quiero una aventura de fantasía con magia y amistades profundas.", max_chars=800)
        modelo = st.selectbox("Modelo", ["M3", "M2", "M1"], format_func=lambda m: {"M3": "M3 · Multimodal (predeterminado)", "M2": "M2 · Metadatos + texto", "M1": "M1 · Solo metadatos"}[m])
        cantidad = st.slider("Número de recomendaciones", 1, len(animes), min(5, len(animes)))
        enviar = st.form_submit_button("Buscar animes")
    if enviar:
        st.session_state.pop("ultima_busqueda", None)
        if not consulta.strip():
            st.warning("Escribe una consulta antes de buscar.")
        else:
            try:
                with st.spinner("Analizando tu consulta…"):
                    encoder = cargar_modelo()
                    tokens = encoder.tokenizer.encode(consulta, add_special_tokens=True, truncation=False, verbose=False)
                    if len(tokens) > encoder.max_seq_length:
                        st.warning(f"Tu consulta tiene {len(tokens)} tokens. Redúcela a {encoder.max_seq_length} para evitar truncamiento.")
                        st.stop()
                    vector = encoder.encode(consulta, normalize_embeddings=True)
                    resultados = ordenar(animes, perfiles, vector, modelo, cantidad)
                st.session_state["ultima_busqueda"] = (consulta, modelo, cantidad, vector, resultados)
            except Exception as error:
                st.error(f"No se pudo completar la búsqueda: {error}")
    if "ultima_busqueda" in st.session_state:
        consulta_real, modelo_real, cantidad_real, vector, resultados = st.session_state["ultima_busqueda"]
        st.subheader(f"Resultados · {modelo_real}")
        st.caption(f"Consulta: {consulta_real}")
        ver_evidencias = st.checkbox("Ver fragmentos originales (solo para revisión privada)", value=False)
        if ver_evidencias and modelo_real != "M1":
            try:
                fragmentos, vectores, fuentes = cargar_evidencias()
            except (OSError, ValueError, KeyError) as error:
                st.warning(f"Evidencias no disponibles: {error}")
                ver_evidencias = False
        for i, fila in resultados.iterrows():
            anime = fila["anime"]
            ficha = metadata.loc[anime]
            with st.container(border=True):
                portada, izquierda, derecha = st.columns([1, 4, 2])
                with portada:
                    imagen = ficha.get("imagen")
                    if isinstance(imagen, str) and imagen.startswith("https://"):
                        st.image(imagen, width=110)
                with izquierda:
                    st.subheader(f"{i + 1}. {anime}")
                    st.write(f"Título del catálogo: {ficha['titulo_catalogo']} · Año: {int(ficha['anio']) if pd.notna(ficha['anio']) else 'Sin dato'}")
                    st.write(f"[Ficha MyAnimeList](https://myanimelist.net/anime/{int(ficha['id_mal'])})")
                with derecha:
                    st.metric("Similitud ponderada", f"{fila['puntuacion']:.4f}")
                with st.expander("¿Cómo se ha calculado esta recomendación?"):
                    pesos = PESOS[modelo_real]
                    explicacion = pd.DataFrame({"Fuente": [ETIQUETAS[m] for m in MODALIDADES], "Peso": pesos, "Similitud": [fila[m] for m in MODALIDADES], "Aportación": [fila[m] * p for m, p in zip(MODALIDADES, pesos)]})
                    st.dataframe(explicacion.round(4), hide_index=True)
                    st.caption("La puntuación final es la suma de las aportaciones. La similitud temática no implica que la opinión sea positiva.")
                    st.write("Etiquetas del catálogo:", ficha["etiquetas"])
                    if ver_evidencias and modelo_real != "M1":
                        for modalidad in ("texto", "audiovisual"):
                            if modalidad == "audiovisual" and modelo_real != "M3":
                                continue
                            indices = np.flatnonzero((fragmentos["anime"].eq(anime) & fragmentos["modalidad"].eq(modalidad)).to_numpy())
                            if len(indices):
                                similitudes = vectores[indices] @ vector
                                indice = indices[int(np.argmax(similitudes))]
                                evidencia = fragmentos.iloc[indice]
                                identificador = evidencia["id_fuente"]
                                st.markdown(f"**Fragmento próximo a la consulta — {ETIQUETAS[modalidad]} · {identificador}**")
                                st.caption(f"Similitud del fragmento: {float(np.max(similitudes)):.4f}. Evidencia orientativa, no explicación causal ni valoración de calidad.")
                                st.text(evidencia["texto"])
                                if fuentes is not None and identificador in fuentes.index:
                                    fuente = fuentes.loc[identificador]
                                    st.write(f"Fuente: {fuente['titulo']}")
                                    st.write(fuente["url"])
elif seccion == "Explorar catálogo":
    st.header("Descubre nuevas series")
    try:
        catalogo = cargar_catalogo()
    except (OSError, ValueError, KeyError) as error:
        st.error(f"Catálogo no disponible: {error}")
        st.stop()
    st.caption(f"{len(catalogo):,} registros · búsqueda por etiquetas, títulos o argumentos. Experimental: independiente de M1–M3.")
    ruta_narrativa = DATOS / "enriquecimiento_500" / "catalogo_enriquecido_500.json"
    propuestas = {}
    muestra = catalogo.iloc[:0].copy()
    if ruta_narrativa.exists():
        try:
            propuestas, auditoria = cargar_propuestas(ruta_narrativa)
            muestra = asociar_catalogo(catalogo, propuestas)
            muestra = muestra.loc[~muestra['_adulto'] & muestra['tags'].map(bool)]
            st.caption(f"Muestra narrativa experimental: {len(muestra)} registros elegibles · {muestra['qid_narrativa'].nunique()} QID distintos. Argumentos de obra o adaptación, no necesariamente de la temporada.")
            with st.expander("Registro de revisión narrativa"):
                st.dataframe(auditoria, hide_index=True)
                st.download_button("Exportar revisión CSV", auditoria.to_csv(index=False).encode('utf-8-sig'), "revision_narrativa.csv", "text/csv")
        except (OSError, ValueError, KeyError) as error:
            st.warning(f"Muestra narrativa no disponible: {error}")
    else:
        st.info("No se encontró el archivo local de argumentos; continúa disponible el catálogo por etiquetas.")
    modos = (["Narrativa + etiquetas", "Solo etiquetas (muestra narrativa)"] if not muestra.empty else []) + ["Semántica IA", "Literal (título o etiquetas)"]
    @st.cache_resource
    def indice_narrativo(textos):
        return calcular_vectores(textos, cargar_modelo())
    @st.cache_resource
    def indice_etiquetas(etiquetas):
        encoder = cargar_modelo()
        return encoder.encode(list(etiquetas), batch_size=64, normalize_embeddings=True, show_progress_bar=True)

    opciones = vocabulario(catalogo)
    with st.form("catalogo_v2_form"):
        consulta = st.text_input("¿Qué te apetece ver?", placeholder="Romance con muchas chicas enamoradas del protagonista", max_chars=800)
        modo = st.radio("Tipo de búsqueda", modos, horizontal=False)
        a,b,c = st.columns(3)
        with a:
            tipos = st.multiselect("Formato", list(FORMATOS), format_func=FORMATOS.get)
            temas = st.multiselect("Etiquetas obligatorias (todas)", opciones)
        with b:
            limitar_anios = st.checkbox("Filtrar por año")
            anios = st.slider("Años", 1900, 2035, (1990, 2026))
        with c:
            nota = st.slider("Puntuación media mínima (catálogo)", 0.0, 10.0, 0.0, .5)
            limitar_episodios = st.checkbox("Filtrar por episodios")
            eps = st.slider("Episodios", 1, 300, (1, 100))
        buscar = st.form_submit_button("Descubrir animes", type="primary")
    if buscar:
        st.session_state.pop("catalogo_v2_resultado", None)
        try:
            modo_muestra = modo in ("Narrativa + etiquetas", "Solo etiquetas (muestra narrativa)")
            semantico = modo != "Literal (título o etiquetas)"
            seleccion = filtros(muestra if modo_muestra else catalogo, tipos, anios if limitar_anios else None, nota, temas, eps if limitar_episodios else None)
            if semantico and not consulta.strip():
                st.warning("Escribe una consulta para usar la búsqueda semántica.")
            elif semantico and not seleccion.empty:
                with st.spinner("Preparando índice de etiquetas y analizando la consulta. La primera búsqueda requiere más trabajo…"):
                    encoder = cargar_modelo()
                    tokens = encoder.tokenizer.encode(consulta, add_special_tokens=True, truncation=False, verbose=False)
                    if len(tokens) > encoder.max_seq_length:
                        st.warning("Consulta demasiado larga: redúcela para evitar truncamiento.")
                        st.stop()
                    vector = encoder.encode(consulta, normalize_embeddings=True)
                    matriz = indice_etiquetas(tuple(opciones))
                    sugeridas = interpretar(consulta)
                    if modo_muestra:
                        textos = tuple(sorted({propuestas[x]['argumento'] for x in muestra['id_mal_narrativa']}))
                        solo = modo == "Solo etiquetas (muestra narrativa)"
                        perfiles_narrativos = None if solo else indice_narrativo(textos)
                        resultado = ranking_narrativo(seleccion, propuestas, opciones, matriz @ vector, textos, perfiles_narrativos, vector, sugeridas, solo)
                    else:
                        resultado = ranking_semantico(seleccion, opciones, matriz @ vector, sugeridas)
                st.session_state["catalogo_v2_resultado"] = (resultado, modo, consulta, sugeridas)
            else:
                resultado = literal(seleccion, consulta)
                st.session_state["catalogo_v2_resultado"] = (resultado, modo, consulta, [])
        except Exception as error:
            st.error(f"No se pudo completar la búsqueda: {error}")
    if "catalogo_v2_resultado" in st.session_state:
        resultado, modo_real, consulta_real, sugeridas = st.session_state["catalogo_v2_resultado"]
        st.subheader(f"{len(resultado):,} registros encontrados o puntuados")
        st.caption(f"{modo_real} · {consulta_real or 'Sin término de búsqueda'}")
        if sugeridas:
            st.caption("Temas detectados (bonificación experimental, no filtros): " + ", ".join(sugeridas))
        if resultado.empty:
            st.info("Sin resultados. Prueba a retirar filtros o cambiar la consulta.")
        else:
            limite = st.selectbox("Resultados visibles", [12, 24, 48], index=0)
            columnas_exportar = ["title", "type", "animeSeason.year", "episodes", "score.arithmeticGeometricMean"]
            columnas_exportar += [c for c in ("ranking", "similitud", "similitud_narrativa", "bonificacion", "id_mal_narrativa", "qid_narrativa") if c in resultado]
            tabla = resultado[columnas_exportar].copy()
            st.download_button("Exportar resultados CSV", tabla.to_csv(index=False).encode("utf-8-sig"), "catalogo_resultados.csv", "text/csv")
            for i in range(0, min(len(resultado),limite),3):
                columnas = st.columns(3)
                for col, (_, ficha) in zip(columnas, resultado.iloc[i:min(i+3,limite)].iterrows()):
                    with col, st.container(border=True):
                        imagen = ficha.get("picture")
                        if isinstance(imagen,str) and imagen.startswith("https://"):
                            st.image(imagen, width=145)
                        st.subheader(str(ficha["title"]))
                        anio = int(ficha["animeSeason.year"]) if pd.notna(ficha["animeSeason.year"]) else "Sin dato"
                        episodios = int(ficha["episodes"]) if pd.notna(ficha["episodes"]) and ficha["episodes"]>0 else "Sin dato"
                        st.caption(f"{FORMATOS.get(ficha['type'], ficha['type'])} · {anio} · Episodios: {episodios}")
                        calificacion = ficha["score.arithmeticGeometricMean"]
                        if pd.notna(calificacion): st.write(f"Puntuación de catálogo: {calificacion:.2f}/10")
                        if "ranking" in ficha:
                            st.write("Etiquetas cercanas: " + ", ".join(ficha["etiquetas_cercanas"]))
                            st.caption(f"Similitud de etiquetas: {ficha['similitud']:.3f} · ajuste temático: +{ficha['bonificacion']:.2f}")
                            if modo_real == "Narrativa + etiquetas":
                                st.metric("Ranking experimental", f"{ficha['ranking']:.3f}")
                                st.caption(f"Similitud narrativa: {ficha['similitud_narrativa']:.3f} · 65 % argumento + 35 % etiquetas + ajuste")
                            if ficha["coincidencias"]: st.caption("Coincidencias explícitas: " + ", ".join(ficha["coincidencias"]))
                        with st.expander("Ficha y etiquetas"):
                            if modo_real in ("Narrativa + etiquetas", "Solo etiquetas (muestra narrativa)") and ficha.get('id_mal_narrativa') in propuestas:
                                fuente = propuestas[ficha['id_mal_narrativa']]
                                st.caption("Correspondencia preliminar a nivel de obra; puede describir el manga o la franquicia. El texto se utiliza para calcular similitud, no se muestra para evitar spoilers.")
                                st.write(f"[Fuente Wikipedia · {fuente['titulo_wikipedia']} · {fuente['idioma']}]({fuente['url_revision']})")
                            st.write("Estudios: " + (", ".join(lista(ficha.get("studios"))) or "Sin dato"))
                            st.write("Etiquetas: " + (", ".join(ficha["tags"]) or "Sin dato"))
                            for url in lista(ficha.get("sources")):
                                if url.startswith("https://myanimelist.net/anime/"):
                                    st.write(f"[Ficha MyAnimeList]({url})")
                                    break
    st.caption("Catálogo: Anime Offline Database (manami-project), instantánea del TFM. Se ocultan registros con etiquetas explícitas de contenido adulto; el filtro es orientativo. Los registros sin etiquetas no se puntúan semánticamente. Las portadas dependen de sus servidores externos.")

else:
    st.header("Resultados de la investigación")
    st.write("Evaluación exploratoria con 15 consultas, 11 animes y relevancia definida manualmente. No es una validación independiente ni una estimación de rendimiento sobre el catálogo general.")
    ruta = DATOS / "metricas_modelos.csv"
    if ruta.exists():
        metricas = pd.read_csv(ruta, index_col=0)
        a,b,c = st.columns(3)
        a.metric("NDCG@3 · M3", f"{metricas.loc['M3','NDCG_3']:.4f}")
        b.metric("Consultas evaluadas", "15")
        c.metric("Series investigadas", "11")
        st.dataframe(metricas.round(4))
        # Se conserva la gráfica agrupada original de Colab, sin duplicar métricas.
    else:
        st.info("No se ha incorporado la tabla de evaluación.")
    for archivo, titulo in [("comparacion_modalidades.png", "Comparación temática"), ("mapa_calor_animes.png", "Perfiles temáticos"), ("evaluacion_modelos.png", "Evaluación de modelos")]:
        ruta = DATOS / archivo
        if ruta.exists():
            st.subheader(titulo)
            st.image(str(ruta))
    st.caption("La modalidad audiovisual se analiza mediante transcripciones. El análisis temático cuenta menciones, no valoraciones positivas. Las fuentes y sus licencias deben revisarse antes de publicar.")
