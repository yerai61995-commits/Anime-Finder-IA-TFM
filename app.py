from pathlib import Path
from html import escape
from urllib.parse import urlsplit
import base64
import binascii
import io
import re
import tempfile
import zlib
import numpy as np
import pandas as pd
import streamlit as st
import requests
from catalogo_v2 import preparar_catalogo, vocabulario, filtros, literal, interpretar, ranking_semantico, FORMATOS, lista
from narrativa_v2 import cargar_propuestas, asociar_catalogo, calcular_vectores, ranking_narrativo
from motor import PESOS, MODALIDADES, NOMBRE_MODELO, cargar_perfiles, ordenar, buscar_catalogo

BASE = Path(__file__).resolve().parent
DATOS = BASE / "datos_privados"
RESULTADOS = BASE / "resultados"
FIGURAS = BASE / "visualizaciones"
EVALUACION = BASE / "evaluacion_final"
ETIQUETAS = {"metadata": "Metadatos", "texto": "Texto escrito", "audiovisual": "Transcripciones"}
st.set_page_config(page_title="Anime Finder IA", page_icon="🎴", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""<style>
.block-container {max-width: 1480px; padding-top: 4.5rem; padding-bottom: 3rem;}
[data-testid="stSidebar"] {border-right: 1px solid #342942;}
[data-testid="stMetric"] {padding: .8rem 1rem; border: 1px solid #392e4e; border-radius: 12px; background: #1c1829;}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius: 15px;}
[data-testid="stForm"] {border: 1px solid #44325b; border-radius: 16px; padding: 1.15rem; background: #191526;}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {font-weight: 650; border-radius: 9px;}
.af-hero {background: linear-gradient(115deg,#231637,#362357 65%,#241c3d); border: 1px solid #543b79; border-radius: 20px; padding: 1.35rem 1.6rem; margin-bottom: .35rem;}
.af-hero .eyebrow {color:#c4b5fd; letter-spacing:.12em; font-size:.75rem; font-weight:700;}
.af-hero h1 {margin:.3rem 0; font-size:clamp(1.7rem,4vw,2.7rem); color:#f8f6ff; line-height:1.15;}
.af-hero p {color:#d8cde9; margin:.6rem 0 0; max-width: 760px;}
[data-testid="stImage"] img {border-radius:10px;}
.stFormSubmitButton > button[kind="primary"] {color:#201433;}
/* Fichas estilo catálogo: sólo presentación, sin modificar la clasificación. */
.af-poster {width:100%; height:clamp(260px,28vw,390px);display:flex;align-items:center;
 justify-content:center;background:#0d0c12;border-radius:12px;overflow:hidden;position:relative;
 border:1px solid #30253b;}
.af-poster img {height:100%;width:100%;object-fit:contain;display:block;}
.af-poster:has(img) {background:linear-gradient(180deg,#13111a,#08080c);}
.af-poster.af-top-pick {border-color:#9c75d5;box-shadow:0 0 0 1px rgba(175,133,229,.30);}
.af-rank {position:absolute;top:10px;left:10px;background:rgba(22,16,36,.94);color:#fff;
 border:1px solid #9873c7;border-radius:8px;padding:5px 9px;font-size:.81rem;font-weight:800;}
.af-rank.af-rank-top {background:#7049a8;border-color:#bd98ed;}
.af-placeholder {color:#b4a8c9;font-size:.85rem;text-align:center;padding:1rem;}
.af-card-title {font-size:1.02rem;font-weight:750;color:#fff;line-height:1.34;height:2.7em;
 overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;
 margin:.75rem 0 .35rem;overflow-wrap:anywhere;}
.af-card-meta {font-size:.81rem;color:#c7c0d0;min-height:1.4em;line-height:1.35;}
.af-card-score {display:flex;align-items:center;justify-content:space-between;gap:.45rem;
 color:#d5c7e4;font-size:.79rem;margin:.75rem 0 .4rem;}
.af-card-score strong {font-weight:750;font-size:.96rem;color:#f5e6ff;white-space:nowrap;}
.af-card-match {font-size:.79rem;color:#d9bdff;background:rgba(109,73,154,.16);
 border:1px solid rgba(139,101,186,.30);border-radius:8px;padding:.42rem .5rem;
 margin:.1rem 0 .65rem;}
.af-card-match strong {color:#fff;font-weight:800;}
.af-card-tags {font-size:.79rem;color:#c9c0d3;min-height:2.65em;line-height:1.35;overflow:hidden;
 display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow-wrap:anywhere;}
/* No cambia ningún otro panel: sólo los contenedores con una portada del catálogo. */
div[data-testid="stVerticalBlockBorderWrapper"]:has(.af-poster) {
 background:rgba(14,12,20,.96);border:1px solid #403148;border-radius:16px;
 box-shadow:0 8px 26px rgba(5,3,14,.18);}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.af-poster):hover {
 border-color:#9366ca;box-shadow:0 12px 30px rgba(5,3,14,.30);}
@media (max-width:640px) {.block-container {padding-top:4rem;}.af-poster {height:330px;}}


/* Identidad visual de Anime Finder IA; no modifica el comportamiento del motor. */
.block-container {max-width: 1310px; padding: 4rem 1.65rem 4rem; margin-inline:auto;}
[data-testid="stAppViewContainer"] {background: radial-gradient(ellipse at 70% 0%, #211241 0%, #140e2a 45%, #110c22 100%);}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {display:none !important;}
.af-brand {font-size:1.55rem;font-weight:840;line-height:1.15;letter-spacing:-.03em;
 color:white;padding:.3rem 0 .45rem;text-shadow:0 2px 15px #140b29;}
.af-brand span {color:#d39cff;}
.af-brand small {display:block;font-size:.68rem;letter-spacing:.07em;
 color:#cdb6e9;font-weight:500;margin-top:.32rem;}
.stButton > button[kind="secondary"] {background:rgba(21,13,39,.84);color:#f5eaff;
 border:1px solid rgba(176,126,236,.48);min-height:44px;}
.stButton > button[kind="primary"] {background:#7744bd;color:#fff;
 border:1px solid #b68cea;min-height:44px;box-shadow:0 4px 18px #12051e66;}
.stButton > button {white-space:normal;}
.af-nav-line {border-bottom:1px solid rgba(190,143,234,.36);margin:.65rem 0 .6rem;}

h1,h2,h3 {color:#f9f4ff; letter-spacing:-.02em;}
.af-search-lead {text-align:center; font-size:1.04rem; color:#e7d8ff; margin:.1rem 0 1rem;}
.af-floating-title {max-width:760px;margin:clamp(7.5rem,13vw,11rem) auto 1.15rem 0;
 padding:.55rem .35rem;text-align:left;background:transparent;border:0;box-shadow:none;}
.af-floating-title p {font-size:.82rem;letter-spacing:.17em;font-weight:750;color:#ecd1ff;
 text-shadow:0 3px 14px #110622;margin:0;}
.af-floating-title h1 {font-family:Georgia,serif;font-size:clamp(2.6rem,5.6vw,5.2rem);
 line-height:1.02;max-width:740px;margin:.32rem 0 .45rem;color:#fff;
 text-shadow:0 4px 27px #0e0522, 0 2px 5px #0e0522;}
.af-floating-title h1 em {font-style:italic;color:#d9a5ff;}
.af-floating-title span {display:block;max-width:600px;font-size:1.05rem;color:#fff;
 text-shadow:0 3px 16px #0b0322;}
.af-featured-art {width:100%;height:clamp(140px,14vw,195px);overflow:hidden;
 background:linear-gradient(130deg,#2c1f3a,#15101d);border-radius:12px;
 border:1px solid #6c4a8f;display:flex;align-items:center;justify-content:center;}
.af-featured-art img {width:100%;height:100%;object-fit:cover;display:block;}
.af-featured-title {height:2.55em;overflow:hidden;font-size:.92rem;color:#fff;font-weight:700;
 line-height:1.26;margin:.55rem 0 .3rem;display:-webkit-box;-webkit-line-clamp:2;
 -webkit-box-orient:vertical;overflow-wrap:anywhere;}
.af-featured-info {color:#bfaed8;font-size:.77rem;min-height:1.5em;margin-bottom:.45rem;}
.af-featured-wrap {background:rgba(22,14,39,.84);padding:.55rem;border-radius:14px;
 border:1px solid rgba(136,96,189,.4);}
.af-featured-wrap:has(img):hover {border-color:#b78cf3;}
.af-mylist-lead {color:#ddcfed;max-width:800px;line-height:1.55;}
.af-featured-caption {color:#baabce;font-size:.84rem;margin:-.35rem 0 .7rem;}

.af-feature {background:linear-gradient(125deg,#2c1a4b,#221536); border:1px solid #674b91;
  border-radius:15px;min-height:110px;padding:1.1rem 1.15rem;margin:.5rem 0 .75rem; }
.af-feature strong{display:block;color:#f8f2ff;font-size:1rem;margin-bottom:.3rem;}
.af-feature span{color:#d2c2e8;font-size:.88rem;line-height:1.5;}
.af-section-title {font-size:1.5rem;font-weight:750;margin:1.5rem 0 .8rem;color:#fcf6ff;}
[data-testid="stForm"] {background:linear-gradient(120deg,#24143d,#1b1434);border:1px solid #74549f;border-radius:17px;}
[data-testid="stForm"] input {font-size:1.06rem;}
.stButton > button {border-radius:12px;border-color:#7854ad;}
.stButton > button:hover {border-color:#d3afff;color:#faf5ff;}
.stFormSubmitButton > button[kind="primary"] {
  background:linear-gradient(90deg,#8451e6,#ba62e4);color:#fff;border:0;border-radius:12px;font-weight:750;
}
.af-note {color:#bfaed8;font-size:.85rem;margin:.1rem 0 .8rem;}
@media (max-width:720px) {
  .block-container {padding: 4rem .85rem 2rem;}
  .af-floating-title {margin:6rem 0 1rem;text-align:left;}
  .af-floating-title h1 {font-size:2.65rem;}
  .af-feature {min-height:0;}
  .af-brand {text-align:center;}
}


/* Estética coherente para los tres apartados académicos, sin alterar los cálculos. */
.af-hero {position:relative;overflow:hidden;isolation:isolate;
 background:radial-gradient(ellipse at 91% 12%,rgba(166,99,231,.42),transparent 40%),
 linear-gradient(115deg,#231637,#352253 68%,#241733);
 border:1px solid rgba(201,150,255,.55);border-radius:20px;padding:2rem 2.2rem;
 margin:.5rem 0 1.3rem;box-shadow:0 12px 32px rgba(8,4,22,.20);}
.af-hero::before {content:"";position:absolute;z-index:-1;right:-110px;top:-150px;
 width:370px;height:370px;border:1px solid rgba(207,163,250,.28);border-radius:50%;
 box-shadow:0 0 0 35px rgba(207,163,250,.04),0 0 0 95px rgba(207,163,250,.03);}
.af-hero .eyebrow {display:inline-block;background:rgba(207,152,251,.13);
 border:1px solid rgba(203,163,250,.35);padding:.3rem .7rem;border-radius:20px;
 color:#f1ceff;letter-spacing:.13em;font-weight:800;}
.af-hero h1 {font-size:clamp(2rem,4vw,3rem);margin:.55rem 0;color:#fff;}
.af-hero p {color:#ebdcf7;font-size:1.04rem;line-height:1.55;max-width:800px;}
.af-model-grid {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.75rem;
 margin:.5rem 0 1.1rem;}
.af-model-card {padding:1rem 1.1rem;background:linear-gradient(145deg,#2c1b42,#1a142c);
 border:1px solid #554071;border-radius:14px;min-width:0;}
.af-model-card:last-child {border-color:#b38bf4;background:linear-gradient(145deg,#3b245f,#231731);}
.af-model-card small {display:block;color:#e5b6ff;font-size:.73rem;font-weight:800;letter-spacing:.1em;}
.af-model-card strong {display:block;color:#fff;font-size:1.04rem;margin:.25rem 0;}
.af-model-card p {margin:.2rem 0;color:#d9cae9;font-size:.9rem;line-height:1.45;}
.af-research-steps {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.65rem;
 margin:.5rem 0 1.25rem;}
.af-research-step {background:#241832;border:1px solid #57406d;border-radius:12px;
 padding:.8rem;color:#e3d8f2;font-size:.85rem;line-height:1.4;}
.af-research-step b {display:block;font-size:.72rem;color:#deaaff;letter-spacing:.07em;margin-bottom:.3rem;}
.af-question {padding:1.2rem 1.35rem;margin:.4rem 0 1rem;background:rgba(132,81,230,.16);
 border-left:4px solid #b68cea;border-radius:10px;font-size:1.08rem;line-height:1.55;color:#fff;}
.af-process,.af-output {padding:1rem 1.25rem;background:#251937;border:1px solid #5b4180;
 border-radius:12px;margin:.3rem 0 .85rem;color:#f4e9ff;line-height:1.55;}
.af-output {background:rgba(145,91,224,.13);border-color:#4e406b;}
.af-architecture-card {padding:1.2rem;background:#21172f;border:1px solid #5d457b;
 border-radius:14px;min-height:180px;margin:.25rem 0 .8rem;}
.af-architecture-card strong {display:block;color:#f1d2ff;font-size:1.04rem;margin-bottom:.55rem;}
.af-architecture-card p {color:#e5d8f0;line-height:1.6;margin:.5rem 0;}
.af-architecture-card em {font-style:normal;color:#d4a0f4;font-weight:800;margin-right:.45rem;}
.af-tech,.af-limit {padding:1rem 1.25rem;background:#23182f;border-left:3px solid #b68cea;
 border-radius:0 11px 11px 0;color:#e8ddec;line-height:1.6;}
.af-limit {background:#291b34;border-color:#e3aac6;}
[data-testid="stMetric"] {background:linear-gradient(145deg,#251a35,#1b142b);
 border:1px solid #594476;}
[data-baseweb="tab"][aria-selected="true"] {background:rgba(151,99,225,.19);}
@media(max-width:850px) {.af-model-grid {grid-template-columns:1fr;}
 .af-research-steps {grid-template-columns:repeat(2,minmax(0,1fr));}}
@media(max-width:500px) {.af-research-steps {grid-template-columns:1fr;}
 .af-architecture-card {min-height:0;}.af-hero {padding:1.35rem;}}

</style>""", unsafe_allow_html=True)


def cabecera(etiqueta, titulo, descripcion):
    # Solo se utiliza con textos fijos definidos en el código.
    st.markdown(f'<div class="af-hero"><div class="eyebrow">{etiqueta}</div><h1>{titulo}</h1><p>{descripcion}</p></div>', unsafe_allow_html=True)



def mostrar_portada_anime():
    """Coloca la ilustración como fondo, detrás del buscador REAL de Streamlit."""
    portada = FIGURAS / "portada_anime_finder.webp"
    if portada.exists():
        # Streamlit no sirve imágenes locales como URL CSS: se incluyen como datos
        # WebP (aprox. 118 KB) para que el fondo funcione también sin red.
        import base64

        imagen_css = base64.b64encode(portada.read_bytes()).decode("ascii")
        st.markdown(
            '<style>'
            '[data-testid="stAppViewContainer"] {'
            'background:#130d26 !important;position:relative;'
            '}'
            '[data-testid="stAppViewContainer"]::before {'
            'content:"";position:absolute;top:0;left:0;right:0;'
            'height:600px;pointer-events:none;z-index:0;'
            'background-image:'
            'linear-gradient(180deg,rgba(15,8,32,.16) 0%,'
            'rgba(15,8,32,.24) 23%,rgba(15,8,32,.72) 57%,'
            '#130d26 100%),'
            'url("data:image/webp;base64,' + imagen_css + '");'
            'background-size:100% 100%,100% auto;'
            'background-position:center top,center top;'
            'background-repeat:no-repeat;'
            '}'
            '[data-testid="stMain"] {position:relative;z-index:1;background:transparent;}'
            '[data-testid="stHeader"] {background:rgba(15,9,30,.46);}'
            '[data-testid="stForm"] {'
            'background:rgba(22,13,44,.88) !important;'
            'backdrop-filter:blur(12px);border:1px solid #9a6ac8;'
            'box-shadow:0 12px 36px rgba(8,4,22,.55);'
            '}'
            '.af-feature {background:rgba(27,16,51,.88);backdrop-filter:blur(9px);}'
            '@media(max-width:720px) {'
            '[data-testid="stAppViewContainer"]::before {'
            'height:500px;background-position:center top,center top;'
            'background-size:100% 100%,auto 500px;}'
            '}'
            '</style>',
            unsafe_allow_html=True,
        )
    st.markdown(
        '<div class="af-floating-title">'
        '<p>DESCUBRE TU PRÓXIMA HISTORIA</p>'
        '<h1>Encuentra tu <em>próximo anime</em></h1>'
        '<span>Descubre historias por sus argumentos, personajes y temáticas, '
        'con investigación multimodal e inteligencia artificial.</span>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="af-search-lead">Escribe lo que te apetece ver. '
        'La búsqueda y los filtros de abajo funcionan de verdad.</p>',
        unsafe_allow_html=True,
    )


def tarjeta_catalogo(ficha, puesto):
    """Presentación únicamente: no modifica los valores del ranking."""
    titulo = escape(str(ficha["title"]), quote=True)
    imagen = ficha.get("picture")
    poster = '<span class="af-placeholder">Sin portada disponible</span>'
    if isinstance(imagen, str):
        try:
            partes = urlsplit(imagen)
            if partes.scheme == "https" and partes.hostname and not partes.username and not partes.password:
                url = escape(imagen, quote=True)
                poster = f'<img src="{url}" alt="Portada de {titulo}" loading="lazy" referrerpolicy="no-referrer">'
        except ValueError:
            pass
    anio = int(ficha["animeSeason.year"]) if pd.notna(ficha["animeSeason.year"]) else "Sin dato"
    episodios = int(ficha["episodes"]) if pd.notna(ficha["episodes"]) and ficha["episodes"] > 0 else "Sin dato"
    formato = escape(str(FORMATOS.get(ficha['type'], ficha['type'])))
    calificacion = ficha["score.arithmeticGeometricMean"]
    nota = f"{calificacion:.2f}/10" if pd.notna(calificacion) else "Sin puntuación"
    temas = ", ".join(lista(ficha.get("etiquetas_cercanas", ficha.get("tags")))[:3]) or "Sin etiquetas"
    puesto_destacado = puesto is not None and puesto <= 3
    clase_poster = "af-poster af-top-pick" if puesto_destacado else "af-poster"
    clase_puesto = "af-rank af-rank-top" if puesto_destacado else "af-rank"
    # La puntuación del buscador es relativa; no es una probabilidad de acierto.
    puntuacion_busqueda = (f'<div class="af-card-match">Puntuación del buscador: '
                           f'<strong>{ficha["ranking"]:.3f}</strong></div>'
                           if "ranking" in ficha and pd.notna(ficha["ranking"]) else "")
    medalla = f'<span class="{clase_puesto}">#{puesto}</span>' if puesto is not None else ""
    return (f'<div class="{clase_poster}">{poster}{medalla}</div>'
            f'<div class="af-card-title" title="{titulo}">{titulo}</div>'
            f'<div class="af-card-meta">{formato} · {anio} · {episodios} episodios</div>'
            f'<div class="af-card-score"><span>Nota del catálogo</span><strong>{nota}</strong></div>'
            f'{puntuacion_busqueda}'
            f'<div class="af-card-tags" title="{escape(temas, quote=True)}">{escape(temas)}</div>')

def mostrar_figura(archivo, titulo, lectura):
    ruta = FIGURAS / archivo
    if ruta.exists():
        st.subheader(titulo)
        st.image(str(ruta), use_container_width=True)
        st.caption(lectura)
    else:
        st.info(f"Figura no disponible: {archivo}")

@st.cache_resource
def cargar_modelo():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(NOMBRE_MODELO, device="cpu")

@st.cache_data
def cargar_datos():
    """Mantiene los archivos originales en local y usa secretos en la nube.

    En Streamlit Cloud se necesitan los mismos perfiles numéricos ya evaluados,
    no versiones inventadas o recalculadas a partir de otras fuentes.
    """
    ruta_perfiles = DATOS / "perfiles_semanticos.npz"
    ruta_metadata = DATOS / "metadata_animes.json"
    if ruta_perfiles.is_file() and ruta_metadata.is_file():
        animes, perfiles = cargar_perfiles(ruta_perfiles)
        metadata = pd.read_json(ruta_metadata)
    else:
        try:
            secretos = st.secrets["laboratorio"]
            perfiles_b64 = secretos["perfiles_npz_base64"]
            metadata_b64 = secretos["metadata_json_base64"]
        except (FileNotFoundError, KeyError) as error:
            raise FileNotFoundError(
                "Faltan los perfiles multimodales del laboratorio. El propietario "
                "de la app debe configurar los secretos privados en Streamlit Cloud "
                "según documentacion/DATOS_LOCALES.md."
            ) from error

        try:
            contenido_perfiles = base64.b64decode(perfiles_b64, validate=True)
            contenido_metadata = base64.b64decode(metadata_b64, validate=True)
        except (binascii.Error, ValueError, TypeError) as error:
            raise ValueError(
                "Los datos privados del laboratorio no tienen un formato válido."
            ) from error

        # El motor existente valida forma, normalización e identificadores.
        # El archivo temporal se borra al salir de este bloque.
        with tempfile.TemporaryDirectory(prefix="anime_finder_lab_") as temporal:
            destino = Path(temporal) / "perfiles_semanticos.npz"
            destino.write_bytes(contenido_perfiles)
            animes, perfiles = cargar_perfiles(destino)
        metadata = pd.read_json(io.BytesIO(contenido_metadata))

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

@st.cache_data(show_spinner="Preparando catálogo de anime…")
def cargar_catalogo():
    """Utiliza la copia local del TFM o recupera su misma edición pública.

    El fallback solo descarga metadatos: no publica argumentos, transcripciones
    ni embeddings de la investigación académica.
    """
    ruta_local = DATOS / "catalogo_animes.json"
    if ruta_local.is_file():
        tabla = pd.read_json(ruta_local)
    else:
        fuente = (
            "https://github.com/manami-project/anime-offline-database/"
            "releases/download/2026-27/anime-offline-database-minified.json"
        )
        respuesta = requests.get(fuente, timeout=(20, 120))
        respuesta.raise_for_status()
        datos = respuesta.json()
        if not isinstance(datos, dict) or not isinstance(datos.get("data"), list):
            raise ValueError("La fuente pública no devolvió un catálogo válido.")
        tabla = pd.json_normalize(datos["data"])
        obligatorias = {
            "title", "type", "animeSeason.year", "episodes", "tags",
            "synonyms", "sources", "picture", "score.arithmeticGeometricMean",
        }
        ausentes = obligatorias.difference(tabla.columns)
        if ausentes:
            raise ValueError(
                "El catálogo público no incluye: " + ", ".join(sorted(ausentes))
            )
    return preparar_catalogo(tabla)

# Selección editorial para explorar; no representa estadísticas de tendencia.
DESTACADOS = [
    ("Frieren", "52991"),
    ("Jujutsu Kaisen", "40748"),
    ("Demon Slayer", "38000"),
    ("Your Name", "32281"),
    ("One Piece", "21"),
]


def ids_guardados():
    """Los identificadores permanecen en la URL (marcador compartible).

    No se almacenan listas de personas diferentes en el servidor.
    """
    raw = st.query_params.get("mi_lista", "")
    if not isinstance(raw, str):
        return []
    ids = []
    for parte in raw.split(",")[:100]:
        if parte.isdigit():
            valor = int(parte)
            if valor not in ids:
                ids.append(valor)
    return ids


def alternar_guardado(identificador):
    ids = ids_guardados()
    if identificador in ids:
        ids.remove(identificador)
    elif len(ids) < 100:
        ids.append(identificador)
    if ids:
        st.query_params["mi_lista"] = ",".join(str(x) for x in ids)
    elif "mi_lista" in st.query_params:
        del st.query_params["mi_lista"]


def fichas_destacadas(catalogo):
    """Encuentra cinco obras del catálogo por su ID MAL, no por una tendencia inventada."""
    buscadas = {mal: nombre for nombre, mal in DESTACADOS}
    encontradas = {}
    patron = re.compile(r"https?://(?:www\.)?myanimelist\.net/anime/(\d+)(?:/|$)")
    for indice, fuentes in catalogo["sources"].items():
        for fuente in lista(fuentes):
            coincidencia = patron.match(fuente)
            if coincidencia:
                mal = coincidencia.group(1)
                if mal in buscadas and mal not in encontradas and not catalogo.at[indice, "_adulto"]:
                    encontradas[mal] = (indice, catalogo.loc[indice])
        if len(encontradas) == len(buscadas):
            break
    return [(nombre, *encontradas[mal]) for nombre, mal in DESTACADOS if mal in encontradas]


def miniatura_destacada(ficha, nombre):
    img = ficha.get("picture")
    portada = '<span class="af-placeholder">Portada no disponible</span>'
    if isinstance(img, str):
        try:
            partes = urlsplit(img)
            if partes.scheme == "https" and partes.hostname and not partes.username and not partes.password:
                url = escape(img, quote=True)
                portada = f'<img src="{url}" alt="Portada de {escape(nombre, quote=True)}" loading="lazy" referrerpolicy="no-referrer">'
        except ValueError:
            pass
    nota = ficha.get("score.arithmeticGeometricMean")
    etiqueta = f"Nota del catálogo: {nota:.1f}/10" if pd.notna(nota) else "Sin puntuación"
    return (
        f'<div class="af-featured-art">{portada}</div>'
        f'<div class="af-featured-title">{escape(nombre)}</div>'
        f'<div class="af-featured-info">{escape(etiqueta)}</div>'
    )


# Navegación superior real, sin menú lateral. Los botones actualizan la página
# antes de que Streamlit dibuje el contenido; no alteran las búsquedas guardadas.
PAGINAS = ["Buscador IA", "Mi lista", "Laboratorio IA", "Investigación", "Sobre el proyecto"]
if st.session_state.get("af_pagina_actual") not in PAGINAS:
    st.session_state["af_pagina_actual"] = "Buscador IA"


def ir_a_pagina(pagina):
    st.session_state["af_pagina_actual"] = pagina


marca, *opciones_menu = st.columns([1.5, 1.05, .75, 1.1, 1, 1.28], gap="small")
with marca:
    st.markdown(
        '<div class="af-brand">Anime Finder <span>IA</span>'
        '<small>DATA SCIENCE · TFM</small></div>',
        unsafe_allow_html=True,
    )
for indice, (pagina, columna) in enumerate(zip(PAGINAS, opciones_menu)):
    with columna:
        st.button(
            pagina,
            key=f"af_navegar_{indice}",
            type="primary" if st.session_state["af_pagina_actual"] == pagina else "secondary",
            use_container_width=True,
            on_click=ir_a_pagina,
            args=(pagina,),
        )
st.markdown('<div class="af-nav-line"></div>', unsafe_allow_html=True)
seccion = st.session_state["af_pagina_actual"]

if seccion == "Laboratorio IA":
    cabecera("EXPERIMENTO ACADÉMICO", "Laboratorio IA", "Compara el aporte de metadatos, fuentes escritas y transcripciones sobre las 11 obras investigadas.")
    try:
        animes, perfiles, metadata = cargar_datos()
    except (OSError, ValueError, KeyError) as error:
        st.error(f"No se pudieron cargar los perfiles: {error}")
        st.stop()
    st.subheader("Comparación M1 · M2 · M3")
    st.caption(f"Recomendaciones semánticas sobre {len(animes)} series investigadas. Las puntuaciones no son porcentajes de compatibilidad.")
    st.markdown(
        '<div class="af-model-grid">'
        '<div class="af-model-card"><small>MODELO M1</small><strong>Solo metadatos</strong>'
        '<p>Punto de partida: características y etiquetas de las obras.</p></div>'
        '<div class="af-model-card"><small>MODELO M2</small><strong>Metadatos y textos</strong>'
        '<p>Añade información procedente de fuentes escritas.</p></div>'
        '<div class="af-model-card"><small>MODELO M3</small><strong>Multimodal</strong>'
        '<p>Combina metadatos, textos y transcripciones para comparar resultados.</p></div>'
        '</div>',
        unsafe_allow_html=True,
    )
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
        evidencias_locales = all(
            (DATOS / nombre).is_file()
            for nombre in ("fragmentos_semanticos.json", "embeddings_fragmentos.npy")
        )
        ver_evidencias = st.checkbox(
            "Ver fragmentos originales (solo para revisión privada)",
            value=False,
            disabled=not evidencias_locales,
        )
        if not evidencias_locales:
            st.caption(
                "Los fragmentos originales no se distribuyen en la web pública. "
                "M1, M2 y M3 sí utilizan sus perfiles numéricos originales para "
                "calcular las recomendaciones."
            )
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
elif seccion == "Buscador IA":
    mostrar_portada_anime()
    try:
        catalogo = cargar_catalogo()
    except (OSError, ValueError, KeyError, requests.RequestException) as error:
        st.error(f"No se pudo cargar el catálogo de animes: {error}")
        st.info(
            "En Streamlit Cloud se intenta descargar la edición pública 2026-27 "
            "de Anime Offline Database. Si el servidor de origen falla, vuelve "
            "a cargar la página. La sección Investigación sigue disponible."
        )
        st.stop()
    if not (DATOS / "catalogo_animes.json").is_file():
        st.caption(
            "Catálogo público de Anime Offline Database, edición 2026-27 "
            "(ODbL/DbCL). La búsqueda por argumentos requiere los textos "
            "narrativos locales del TFM, que no se publican en GitHub."
        )
    ruta_narrativa = DATOS / "enriquecimiento_500" / "catalogo_enriquecido_500.json"
    propuestas = {}
    auditoria = None
    muestra = catalogo.iloc[:0].copy()
    try:
        if ruta_narrativa.is_file():
            propuestas, auditoria = cargar_propuestas(ruta_narrativa)
        else:
            # La copia privada del TFM no se publica en GitHub. Si el propietario
            # la ha configurado en Streamlit Cloud, restaurar temporalmente
            # los mismos registros sin cambiar la evaluación ni el ranking.
            try:
                contenido_b64 = st.secrets["narrativa"]["catalogo_zlib_base64"]
            except (FileNotFoundError, KeyError):
                contenido_b64 = None
            if contenido_b64:
                contenido_comprimido = base64.b64decode(contenido_b64, validate=True)
                contenido_json = zlib.decompress(contenido_comprimido)
                with tempfile.TemporaryDirectory(prefix="anime_narrativa_") as temporal:
                    ruta_temporal = Path(temporal) / "catalogo_enriquecido_500.json"
                    ruta_temporal.write_bytes(contenido_json)
                    propuestas, auditoria = cargar_propuestas(ruta_temporal)
        if propuestas:
            muestra = asociar_catalogo(catalogo, propuestas)
            muestra = muestra.loc[~muestra['_adulto'] & muestra['tags'].map(bool)]
    except (OSError, ValueError, KeyError, binascii.Error, zlib.error) as error:
        st.warning(f"Muestra narrativa no disponible: {error}")
    if muestra.empty:
        st.info(
            "El motor narrativo no está habilitado en esta instalación: faltan "
            "los argumentos revisados o no hay asociaciones válidas. "
            "Puedes utilizar Semántica IA o búsqueda literal mientras tanto."
        )
    modos = (["Narrativa + etiquetas", "Solo etiquetas (muestra narrativa)"] if not muestra.empty else []) + ["Semántica IA", "Literal (título o etiquetas)"]
    elegibles = int((~catalogo['_adulto']).sum())
    con_etiquetas = int((~catalogo['_adulto'] & catalogo['tags'].map(bool)).sum())
    n_qid = int(muestra['qid_narrativa'].nunique()) if not muestra.empty else 0
    def numero(n):
        return f"{n:,}".replace(",", ".")
    nombres_modo = {
        "Narrativa + etiquetas": f"IA narrativa · {numero(n_qid)} QID distintos",
        "Solo etiquetas (muestra narrativa)": f"Control experimental · {numero(n_qid)} QID distintos",
        "Semántica IA": f"IA por etiquetas · {numero(con_etiquetas)} registros",
        "Literal (título o etiquetas)": f"Búsqueda literal sin IA · {numero(elegibles)} registros",
    }
    @st.cache_resource
    def indice_narrativo(textos):
        return calcular_vectores(textos, cargar_modelo())
    @st.cache_resource
    def indice_etiquetas(etiquetas):
        encoder = cargar_modelo()
        return encoder.encode(list(etiquetas), batch_size=64, normalize_embeddings=True, show_progress_bar=True)

    opciones = vocabulario(catalogo)
    with st.form("catalogo_v2_form"):
        consulta = st.text_input("¿Qué anime, historia o temática buscas?", placeholder="Ej. Romance escolar con comedia y personajes profundos", max_chars=800, key="af_consulta_principal")
        modo = st.selectbox("Motor de búsqueda", modos, format_func=nombres_modo.get)
        with st.expander("Filtros avanzados (opcionales)"):
            a,b,c = st.columns(3)
            with a:
                tipos = st.multiselect("Formato", list(FORMATOS), format_func=FORMATOS.get)
                tema_rapido = st.selectbox(
                    "Temática (opcional)",
                    ["Cualquiera", "Acción", "Romance", "Fantasía", "Misterio", "Comedia"],
                    help="Filtra por temática sin cambiar el motor de búsqueda.",
                )
                temas = st.multiselect("Etiquetas obligatorias (todas)", opciones)
            with b:
                limitar_anios = st.checkbox("Filtrar por año")
                anios = st.slider("Años", 1900, 2035, (1990, 2026))
            with c:
                nota = st.slider("Puntuación media mínima (catálogo)", 0.0, 10.0, 0.0, .5)
                limitar_episodios = st.checkbox("Filtrar por episodios")
                eps = st.slider("Episodios", 1, 300, (1, 100))
        buscar = st.form_submit_button("Buscar animes", type="primary", use_container_width=True)
    st.caption("IA narrativa: mayor profundidad en una muestra pequeña. IA por etiquetas: mayor cobertura. Resultados orientativos, no probabilidades de acierto.")

    # Una selección visual de títulos reales, no un ranking ni una tendencia calculada.
    destacados = fichas_destacadas(catalogo)
    if destacados:
        st.markdown('<div class="af-section-title">Animes destacados</div>', unsafe_allow_html=True)
        st.markdown('<p class="af-featured-caption">Cinco títulos para explorar. Es una selección editorial, no el resultado de los modelos M1–M3 ni una lista de tendencias.</p>', unsafe_allow_html=True)
        ids_lista = set(ids_guardados())
        for columna, (nombre, identificador, ficha) in zip(st.columns(len(destacados), gap="small"), destacados):
            with columna:
                st.markdown('<div class="af-featured-wrap">' + miniatura_destacada(ficha, nombre) + '</div>', unsafe_allow_html=True)
                guardado = identificador in ids_lista
                st.button(
                    "Quitar de Mi lista" if guardado else "Guardar en Mi lista",
                    key=f"af_destacado_{identificador}",
                    use_container_width=True,
                    on_click=alternar_guardado,
                    args=(int(identificador),),
                )

    # Estas tarjetas solo explican funciones existentes. Los controles reales son los del formulario.
    tarjetas = st.columns(3)
    for columna, titulo, descripcion in zip(tarjetas,
        ["Búsqueda inteligente", "IA semántica", "Catálogo de anime"],
        ["Describe una trama, un personaje o un tema en tus propias palabras.",
         "Compara significados con etiquetas o argumentos, según la fuente disponible.",
         f"{numero(len(catalogo))} registros del catálogo original. La cobertura narrativa es menor."]):
        with columna:
            st.markdown(
                '<div class="af-feature"><strong>' + escape(titulo) +
                '</strong><span>' + escape(descripcion) + '</span></div>',
                unsafe_allow_html=True,
            )

    with st.expander("Cobertura y funcionamiento de los motores"):
        a,b,c = st.columns(3)
        a.metric("QID narrativos", numero(n_qid))
        b.metric("Registros con etiquetas", numero(con_etiquetas))
        c.metric("Registros elegibles", numero(elegibles))
        st.write(f"Catálogo total: {numero(len(catalogo))} registros. La muestra narrativa contiene {numero(len(muestra))} asociaciones elegibles y {numero(n_qid)} QID distintos; no equivalen a franquicias únicas. Los argumentos pueden corresponder a una obra o adaptación, no necesariamente a la temporada.")
        st.write("MiniLM compara el significado de consultas, etiquetas y argumentos mediante embeddings. El laboratorio M1–M3 analiza otras 11 obras como experimento académico separado.")
        if auditoria is not None:
            st.write("Registro de revisión narrativa")
            st.dataframe(auditoria, hide_index=True)
            st.download_button("Exportar revisión CSV", auditoria.to_csv(index=False).encode('utf-8-sig'), "revision_narrativa.csv", "text/csv")
    if buscar:
        st.session_state.pop("catalogo_v2_resultado", None)
        try:
            modo_muestra = modo in ("Narrativa + etiquetas", "Solo etiquetas (muestra narrativa)")
            semantico = modo != "Literal (título o etiquetas)"
            tematicas = {
                "Acción": "action", "Romance": "romance", "Fantasía": "fantasy",
                "Misterio": "mystery", "Comedia": "comedy",
            }
            etiquetas_elegidas = list(temas)
            if tema_rapido in tematicas and tematicas[tema_rapido] not in etiquetas_elegidas:
                etiquetas_elegidas.append(tematicas[tema_rapido])
            seleccion = filtros(
                muestra if modo_muestra else catalogo,
                tipos, anios if limitar_anios else None, nota,
                etiquetas_elegidas, eps if limitar_episodios else None,
            )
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
        st.subheader("Resultados de búsqueda")
        st.caption(f"{numero(len(resultado))} resultados puntuados o encontrados · {nombres_modo.get(modo_real, modo_real)}")
        st.write("Consulta:", consulta_real or "Sin término de búsqueda")
        with st.expander("Interpretar estos resultados"):
            if modo_real != "Literal (título o etiquetas)":
                st.write("Ordenados por puntuación de ranking, no por probabilidad de acierto. No existe un umbral validado de relevancia.")
            if sugeridas:
                st.write("Temas detectados (bonificación experimental, no filtros): " + ", ".join(sugeridas))
            st.caption("La puntuación de catálogo sobre 10 es diferente de la puntuación del motor de búsqueda.")
        if resultado.empty:
            st.info(
                "Sin resultados para esta consulta con el motor y los filtros seleccionados. "
                "Prueba a quitar las etiquetas obligatorias o elegir «Cualquiera» "
                "en temática. Si buscas una historia por su argumento, utiliza "
                "«Narrativa + etiquetas» cuando esté disponible."
            )
        else:
            limite = st.selectbox("Resultados visibles", [12, 24, 48], index=0)
            columnas_exportar = ["title", "type", "animeSeason.year", "episodes", "score.arithmeticGeometricMean"]
            columnas_exportar += [c for c in ("ranking", "similitud", "similitud_narrativa", "bonificacion", "id_mal_narrativa", "qid_narrativa") if c in resultado]
            tabla = resultado[columnas_exportar].copy()
            st.download_button("Exportar resultados CSV", tabla.to_csv(index=False).encode("utf-8-sig"), "catalogo_resultados.csv", "text/csv")
            # Más portadas visibles en escritorio, sin alterar el orden del ranking.
            por_fila = 4
            for i in range(0, min(len(resultado), limite), por_fila):
                columnas = st.columns(por_fila, gap="medium")
                for j, (col, (identificador, ficha)) in enumerate(
                    zip(columnas, resultado.iloc[i:min(i + por_fila, limite)].iterrows())
                ):
                    with col, st.container(border=True):
                        st.markdown(tarjeta_catalogo(ficha, i+j+1), unsafe_allow_html=True)
                        st.button(
                            "Quitar de Mi lista" if identificador in ids_guardados() else "Guardar en Mi lista",
                            key=f"af_busqueda_guardar_{identificador}",
                            use_container_width=True,
                            on_click=alternar_guardado,
                            args=(int(identificador),),
                        )
                        with st.expander("Por qué se recomienda"):
                            st.text(str(ficha["title"]))
                            if "ranking" in ficha:
                                st.write(f"Similitud de etiquetas: {ficha['similitud']:.3f} · ajuste temático: +{ficha['bonificacion']:.2f}")
                                if modo_real == "Narrativa + etiquetas":
                                    st.write(f"Similitud narrativa: {ficha['similitud_narrativa']:.3f}")
                                    st.caption("65 % argumento + 35 % etiquetas + ajuste temático.")
                                if ficha["coincidencias"]:
                                    st.caption("Coincidencias explícitas: " + ", ".join(ficha["coincidencias"]))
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

elif seccion == "Mi lista":
    cabecera(
        "GUARDA LO QUE QUIERES VER",
        "Mi lista de anime",
        "Guarda animes desde los destacados o los resultados del buscador."
    )
    st.markdown(
        '<p class="af-mylist-lead">Los animes elegidos se guardan en la dirección web '
        'de esta página: añádela a favoritos para recuperarlos más adelante o '
        'compártela con quien quieras. No hace falta cuenta ni se guardan datos '
        'personales en el servidor.</p>',
        unsafe_allow_html=True,
    )
    guardados = ids_guardados()
    if not guardados:
        st.info("Tu lista está vacía. Ve al Buscador IA para añadir animes.")
        st.button("Explorar animes", on_click=ir_a_pagina, args=("Buscador IA",))
    else:
        try:
            catalogo_lista = cargar_catalogo()
        except (OSError, ValueError, KeyError) as error:
            st.error(f"No se pudo cargar tu lista: {error}")
            st.stop()
        validos = [i for i in guardados if 0 <= i < len(catalogo_lista) and not catalogo_lista.at[i, "_adulto"]]
        st.caption(f"{len(validos)} animes guardados · Para conservar tu lista después de cerrar el navegador, guarda esta página en favoritos.")
        if validos:
            exportar = catalogo_lista.loc[validos, ["title", "type", "animeSeason.year", "episodes"]].copy()
            exportar.insert(0, "ID_catalogo", validos)
            st.download_button(
                "Descargar mi lista (CSV)",
                exportar.to_csv(index=False).encode("utf-8-sig"),
                "mi_lista_anime_finder.csv",
                "text/csv",
            )
            for inicio in range(0, len(validos), 4):
                columnas = st.columns(4, gap="medium")
                for columna, identificador in zip(columnas, validos[inicio:inicio + 4]):
                    with columna, st.container(border=True):
                        ficha = catalogo_lista.loc[identificador]
                        st.markdown(tarjeta_catalogo(ficha, None), unsafe_allow_html=True)
                        st.button(
                            "Quitar de Mi lista",
                            key=f"af_lista_quitar_{identificador}",
                            use_container_width=True,
                            on_click=alternar_guardado,
                            args=(int(identificador),),
                        )

elif seccion == "Investigación":
    cabecera("RESUMEN MULTIMODAL · TFM", "De los datos a los insights", "Investigación sobre cómo las fuentes escritas y las transcripciones aportan información temática complementaria acerca del anime.")
    a,b,c,d = st.columns(4)
    a.metric("Documentos", "24")
    b.metric("Fuentes escritas", "16")
    c.metric("Transcripciones", "8")
    d.metric("Palabras del corpus", "223.194")
    st.markdown(
        '<div class="af-research-steps">'
        '<div class="af-research-step"><b>01 · RECOPILAR</b>Fuentes escritas y transcripciones</div>'
        '<div class="af-research-step"><b>02 · PREPARAR</b>Limpiar y unificar el corpus</div>'
        '<div class="af-research-step"><b>03 · ANALIZAR</b>Resumir, detectar patrones y visualizar</div>'
        '<div class="af-research-step"><b>04 · EVALUAR</b>Comparar M1, M2 y M3</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    resumen, temas, modelos, ampliacion, fuentes = st.tabs(["Resumen global", "Análisis temático", "Modelos M1–M3", "Extensión narrativa", "Fuentes"])
    with resumen:
        st.subheader("Pregunta de investigación")
        st.markdown(
            '<div class="af-question">¿Qué información complementaria aportan las fuentes '
            'escritas y las transcripciones, y cómo puede ayudar a recuperar obras relevantes?</div>',
            unsafe_allow_html=True,
        )
        st.subheader("Síntesis global")
        st.write("Las fuentes escritas concentran descripciones de argumentos, relaciones entre personajes y mundos narrativos. En la muestra comparativa, las transcripciones de podcasts aportan más menciones relativas a humor, animación y romance. Los artículos académicos amplían el contexto hacia la puesta en escena, las comunidades de aficionados, las franquicias y la dimensión existencial de las historias.")
        st.write("La fantasía caracteriza especialmente a Frieren y Dandadan, el compañerismo a Spy × Family y la acción a Kaiju No. 8. Son patrones descriptivos de los documentos seleccionados, no valoraciones de calidad ni preferencias de todos los espectadores.")
        st.subheader("Cómo se generó el resumen")
        a,b,c=st.columns(3)
        a.metric("Resumen base", "7.200 palabras")
        b.metric("Resumen adaptado", "6.730 palabras")
        c.metric("Reducción", "96,98 %")
        st.write("Se comparó una extracción TF-IDF por cercanía al centroide documental con una adaptación por tipo de fuente (resumen académico, introducción y argumento enciclopédico, fragmentos de transcripción con filtrado de promociones). La síntesis global es interpretativa y contó con asistencia de IA.")
        st.caption("6.730 corresponde a la reconstrucción verificada, no a las 6.542 palabras de la síntesis histórica no recuperada. La reducción mide extensión, no fidelidad semántica.")
    with temas:
        st.write("11 obras, 26 registros comparables y 59.584 palabras. Se cuentan menciones de diez categorías por cada 1.000 palabras, equilibrando fuentes y modalidades.")
        mostrar_figura("comparacion_modalidades.png", "1 · Comparación temática entre modalidades", "Compañerismo y fantasía destacan en las fuentes escritas; humor y animación, en las transcripciones. No se mide sentimiento.")
        mostrar_figura("mapa_calor_animes.png", "2 · Perfiles temáticos por anime", "La ausencia de una palabra clave no implica la ausencia de ese tema. Las cifras no son puntuaciones de calidad.")
    with modelos:
        st.write("Experimento académico sobre 11 obras y 15 consultas. M1 usa solo metadatos, M2 añade texto y M3 incorpora transcripciones. Los perfiles se comparan mediante embeddings MiniLM y similitud coseno.")
        st.table(pd.DataFrame({"Modelo":["M1","M2","M3"],"Metadatos":["100 %","50 %","50 %"],"Texto":["0 %","50 %","25 %"],"Transcripción":["0 %","0 %","25 %"]}).set_index("Modelo"))
        ruta = RESULTADOS / "metricas_modelos.csv"
        if ruta.exists():
            metricas = pd.read_csv(ruta,index_col=0)
            a,b,c=st.columns(3)
            a.metric("M1 · NDCG@3", f"{metricas.loc['M1','NDCG_3']:.4f}")
            b.metric("M2 · NDCG@3", f"{metricas.loc['M2','NDCG_3']:.4f}")
            c.metric("M3 · NDCG@3", f"{metricas.loc['M3','NDCG_3']:.4f}")
            st.dataframe(metricas.round(4), use_container_width=True)
        mostrar_figura("evaluacion_modelos.png", "3 · Evaluación de modelos", "M3 obtiene el mejor NDCG@3 histórico. Los juicios originales de las 15 consultas no están disponibles; no es una evaluación independiente ni generalizable al catálogo.")
    with ampliacion:
        st.write("Experimento separado: 164 candidatos procesados, 148 argumentos recuperados y 145 preselecciones. Se comparan argumentos + etiquetas frente a solo etiquetas en cinco consultas, sobre la misma muestra.")
        ruta=EVALUACION / "metricas_narrativa_resumen.csv"
        if ruta.exists():
            m=pd.read_csv(ruta).set_index("metodo")
            a,b=st.columns(2)
            a.metric("Solo etiquetas · NDCG@3",f"{m.loc['etiquetas','ndcg_3']:.4f}")
            b.metric("Narrativa · NDCG@3",f"{m.loc['narrativa','ndcg_3']:.4f}")
            st.dataframe(m.round(4),use_container_width=True)
        mostrar_figura("comparacion_narrativa_v2.png", "4 · Evaluación de la extensión narrativa", "Evaluación inicial con asistencia de IA y revisión humana posterior de 43 de los 44 pares evaluados. La revisión no fue independiente. Ambos métodos fallaron en la consulta sobre apocalipsis zombi. No se puede comparar directamente con M1–M3.")
        st.caption("El NDCG ideal se calcula sobre la unión de los top 5, no sobre todas las obras.")    
    with fuentes:
        st.write("Cuatro artículos académicos, doce artículos de Wikipedia y ocho transcripciones del podcast Anime Brain Freeze. Se analizan transcripciones de habla real, no imágenes ni señales de audio.")
        ruta=RESULTADOS / "registro_fuentes.csv"
        if ruta.exists():
            tabla=pd.read_csv(ruta)
            st.dataframe(tabla,hide_index=True,use_container_width=True)
            st.download_button("Descargar registro de fuentes",ruta.read_bytes(),"registro_fuentes.csv","text/csv")
        st.caption("Se publican procedencia y resultados agregados; el corpus y los vectores se mantienen fuera del repositorio por precaución con derechos de terceros.")
    st.info("Alcance: investigación exploratoria con selección intencional de fuentes, cobertura desigual y sin evaluación humana independiente.")

elif seccion == "Sobre el proyecto":
    cabecera("DATA SCIENCE CON IA", "Anime Finder IA", "Prototipo académico de resumen multimodal, análisis de contenido y búsqueda semántica. The Big School · TFM 2026.")
    st.subheader("Arquitectura de la investigación")
    st.markdown(
        '<div class="af-process">PDF, Wikipedia y SRT → Extracción y limpieza '
        '→ Corpus unificado</div>', unsafe_allow_html=True,
    )
    a,b=st.columns(2)
    with a:
        st.markdown(
            '<div class="af-architecture-card"><strong>Investigación principal</strong>'
            '<p><em>01</em>Corpus → TF-IDF y resumen → análisis temático → visualizaciones</p>'
            '<p><em>02</em>Corpus + metadatos → embeddings M1–M3 → evaluación académica</p>'
            '</div>', unsafe_allow_html=True,
        )
    with b:
        st.markdown(
            '<div class="af-architecture-card"><strong>Ampliación independiente</strong>'
            '<p><em>03</em>Catálogo + argumentos de Wikipedia → embeddings '
            '→ búsqueda narrativa → evaluación adicional</p>'
            '</div>', unsafe_allow_html=True,
        )
    st.markdown(
        '<div class="af-output"><strong>Resultado común:</strong> '
        'aplicación Streamlit y resultados documentados en GitHub.</div>',
        unsafe_allow_html=True,
    )
    st.subheader("Tecnologías")
    st.markdown(
        '<div class="af-tech">Python · pandas · NumPy · scikit-learn / TF-IDF '
        '· Sentence Transformers / MiniLM · similitud coseno · Streamlit · GitHub.</div>',
        unsafe_allow_html=True,
    )
    st.subheader("Límites y trabajo futuro")
    st.markdown(
        '<div class="af-limit">Ampliar la cobertura de argumentos, validar las '
        'correspondencias por franquicia, mejorar consultas complejas, introducir '
        'juicios humanos independientes y facilitar la reproducción con datos '
        'autorizados. No es un servicio comercial ni un chatbot generativo.</div>',
        unsafe_allow_html=True,
    )
    st.markdown("[Consultar README, notebook, resultados y condiciones de datos](https://github.com/yerai61995-commits/Anime-Finder-IA-TFM)")
