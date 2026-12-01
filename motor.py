"""Motor de ranking con los mismos pesos usados en el notebook del TFM."""
from pathlib import Path
import numpy as np
import pandas as pd

PESOS = {"M1": (1., 0., 0.), "M2": (.5, .5, 0.), "M3": (.5, .25, .25)}
MODALIDADES = ("metadata", "texto", "audiovisual")
NOMBRE_MODELO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def cargar_perfiles(ruta):
    with np.load(Path(ruta), allow_pickle=False) as archivo:
        animes = archivo["animes"].astype(str)
        perfiles = np.stack([archivo[m] for m in MODALIDADES], axis=1)
    if animes.ndim != 1 or len(set(animes)) != len(animes):
        raise ValueError("Los identificadores de anime no son únicos.")
    if perfiles.shape != (len(animes), 3, 384) or not np.isfinite(perfiles).all():
        raise ValueError("Dimensiones o valores de perfiles no válidos.")
    if not np.allclose(np.linalg.norm(perfiles, axis=2), 1, atol=1e-4):
        raise ValueError("Los perfiles no están normalizados.")
    return animes, perfiles


def ordenar(animes, perfiles, vector, modelo="M3", cantidad=5):
    vector = np.asarray(vector, dtype=float)
    if vector.shape != (384,) or not np.isfinite(vector).all():
        raise ValueError("Vector de consulta no válido.")
    if not np.isclose(np.linalg.norm(vector), 1, atol=1e-4):
        raise ValueError("Vector de consulta no normalizado.")
    similitudes = perfiles @ vector
    puntuaciones = similitudes @ np.asarray(PESOS[modelo])
    resultados = pd.DataFrame(similitudes, columns=MODALIDADES)
    resultados.insert(0, "anime", animes)
    resultados["puntuacion"] = puntuaciones
    return resultados.sort_values("puntuacion", ascending=False, kind="stable").head(cantidad).reset_index(drop=True)


def buscar_catalogo(catalogo, consulta, limite=50):
    """Búsqueda literal: todos los términos deben aparecer en título, alias o etiquetas."""
    palabras = consulta.casefold().split()
    if not palabras:
        return catalogo.iloc[0:0]
    def unir(valor):
        return " ".join(str(x) for x in valor) if isinstance(valor, (list, tuple)) else ""
    titulos = catalogo["title"].fillna("").astype(str).str.casefold()
    alias = catalogo["synonyms"].map(unir).str.casefold()
    etiquetas = catalogo["tags"].map(unir).str.casefold()
    campos = titulos + " " + alias + " " + etiquetas
    coincide = pd.Series(True, index=catalogo.index)
    for palabra in palabras:
        coincide &= campos.str.contains(palabra, regex=False, na=False)
    resultado = catalogo.loc[coincide].copy()
    resultado["_titulo_exacto"] = titulos.loc[coincide].eq(consulta.strip().casefold())
    resultado["_titulo_contiene"] = titulos.loc[coincide].str.contains(consulta.strip().casefold(), regex=False)
    return resultado.sort_values(["_titulo_exacto", "_titulo_contiene", "title"], ascending=[False, False, True]).head(limite).drop(columns=["_titulo_exacto", "_titulo_contiene"])
