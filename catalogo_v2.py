"""Buscador exploratorio basado en etiquetas; independiente de M1-M3."""
import numpy as np
import pandas as pd
import re
import unicodedata

ADULTO = {'hentai', 'adult audience only', 'pornography'}
FORMATOS = {'TV':'Serie TV', 'MOVIE':'Película', 'OVA':'OVA', 'ONA':'ONA', 'SPECIAL':'Especial', 'UNKNOWN':'Desconocido'}

def lista(v):
    return [str(x) for x in v if isinstance(x,str) and x.strip()] if isinstance(v,(list,tuple,np.ndarray)) else []

def normalizar(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',str(s).casefold()) if not unicodedata.combining(c))

def preparar_catalogo(df):
    df=df.reset_index(drop=True).copy()
    df['tags']=df['tags'].map(lambda x: sorted(set(t.strip().casefold() for t in lista(x))))
    df['_adulto']=df['tags'].map(lambda x: bool(ADULTO.intersection(x)))
    df['_literal']=[normalizar(' '.join([str(t)]+lista(a)+tags)) for t,a,tags in zip(df['title'],df['synonyms'],df['tags'])]
    return df

def vocabulario(df):
    return sorted({t for tags in df['tags'] for t in tags})

def filtros(df, formatos=(), anios=None, nota=0, etiquetas=(), episodios=None):
    mask=~df['_adulto']
    if formatos: mask &= df['type'].isin(formatos)
    if anios is not None: mask &= df['animeSeason.year'].between(*anios)
    if nota>0: mask &= df['score.arithmeticGeometricMean'].ge(nota)
    if etiquetas: mask &= df['tags'].map(lambda ts: set(etiquetas).issubset(ts))
    if episodios is not None: mask &= df['episodes'].between(*episodios)
    return df.loc[mask].copy()

# Traducciones orientativas para la búsqueda por palabras clave sin IA.
# No sustituyen la comprensión narrativa ni presuponen información sobre tramas.
SINONIMOS_ETIQUETAS = {
    'romantico': 'romance', 'romantica': 'romance', 'amor': 'romance',
    'enamorado': 'romance', 'enamorada': 'romance', 'enamorados': 'romance',
    'escolar': 'school', 'escuela': 'school', 'instituto': 'school',
    'colegio': 'school', 'secundaria': 'school',
    'fantasia': 'fantasy', 'magia': 'magic',
    'aventura': 'adventure', 'aventuras': 'adventure',
    'comedia': 'comedy', 'humor': 'comedy',
    'accion': 'action', 'misterio': 'mystery',
    'terror': 'horror', 'deporte': 'sports', 'deportes': 'sports',
    'zombis': 'zombie', 'zombies': 'zombie',
}
PALABRAS_GENERICAS = {
    'un', 'una', 'unos', 'unas', 'de', 'del', 'el', 'la', 'los', 'las',
    'en', 'por', 'para', 'con', 'sin', 'y', 'o', 'a', 'al', 'que',
    'quiero', 'busco', 'buscar', 'recomienda', 'recomiendas',
    'anime', 'animes', 'serie', 'series', 'historia', 'historias',
    'sobre', 'donde', 'hay', 'tenga', 'tengan', 'sea', 'es', 'se',
    'su', 'sus', 'mi', 'me', 'muy', 'mas', 'como', 'pero', 'tipo',
}


def literal(df, consulta):
    """Primero coincidencia literal; si falla, palabras clave orientativas.

    El fallback solo utiliza palabras presentes en títulos, alias o etiquetas.
    Nunca inventa argumentos ni aplica los pesos de los modelos académicos.
    """
    q = normalizar(consulta.strip())
    if not q:
        return df.copy()
    palabras = re.findall(r'[a-z0-9]+', q)
    if not palabras:
        return df.iloc[:0].copy()

    mask = np.ones(len(df), dtype=bool)
    for palabra in palabras:
        mask &= df['_literal'].str.contains(palabra, regex=False).to_numpy()
    if mask.any():
        r = df.loc[mask].copy()
        r['_exacto'] = r['title'].map(normalizar).eq(q)
        r['_titulo'] = r['title'].map(normalizar).str.contains(q, regex=False)
        r['_coincidencia_literal'] = 'literal'
        return r.sort_values(
            ['_exacto', '_titulo', 'title'], ascending=[False, False, True]
        )

    # Una descripción larga rara vez coincide palabra por palabra.
    # Ofrecer coincidencias PARCIALES claramente etiquetadas, nunca semánticas.
    claves = list(dict.fromkeys(
        SINONIMOS_ETIQUETAS.get(palabra, palabra)
        for palabra in palabras
        if palabra not in PALABRAS_GENERICAS and len(palabra) >= 3
    ))
    if not claves:
        return df.iloc[:0].copy()
    conteos = np.zeros(len(df), dtype=np.int16)
    for palabra in claves:
        conteos += df['_literal'].str.contains(
            palabra, regex=False
        ).to_numpy(dtype=np.int16)
    # Si hay varias palabras informativas, exigir al menos dos coincidencias.
    minimo = 2 if len(claves) >= 2 else 1
    mask = conteos >= minimo
    if not mask.any():
        return df.iloc[:0].copy()
    r = df.loc[mask].copy()
    r['_palabras_coincidentes'] = conteos[mask]
    r['_coincidencia_literal'] = 'parcial'
    return r.sort_values(
        ['_palabras_coincidentes', 'title'], ascending=[False, True],
        kind='stable',
    )

def interpretar(consulta):
    q=normalizar(consulta)
    sugeridas=[]
    if re.search(r'\bharem\b',q) or re.search(r'\b(?:varias|muchas|multiples)\s+(?:mujeres|chicas|pretendientas)\b',q):
        sugeridas.append('harem')
    for patron, tag in [(r'\b(?:romance|romantico|romantica)\b','romance'),(r'\b(?:isekai|otro mundo)\b','isekai'),(r'\b(?:fantasia|fantasy)\b','fantasy'),(r'\b(?:comedia|humor)\b','comedy'),(r'\b(?:accion|action)\b','action')]:
        if re.search(patron,q): sugeridas.append(tag)
    return sugeridas

def ranking_semantico(df, tags, similitudes, sugeridas=()):
    """Media de hasta 3 etiquetas más cercanas. Bonus explícito de 0.06 por etiqueta sugerida, máx 0.12."""
    lookup={t:float(v) for t,v in zip(tags,similitudes)}
    registros=[]
    for idx, ts in df['tags'].items():
        if not ts: continue
        cercanas=sorted(((t,lookup[t]) for t in ts if t in lookup), key=lambda x:(-x[1],x[0]))[:3]
        if not cercanas: continue
        base=float(np.mean([v for _,v in cercanas]))
        coincidencias=[t for t in sugeridas if t in ts]
        bonus=min(.12,.06*len(coincidencias))
        registros.append((idx,base,bonus,base+bonus,[t for t,_ in cercanas],coincidencias))
    if not registros: return df.iloc[:0].copy()
    scores=pd.DataFrame(registros,columns=['indice','similitud','bonificacion','ranking','etiquetas_cercanas','coincidencias']).set_index('indice')
    return df.join(scores,how='inner').sort_values(['ranking','title'],ascending=[False,True],kind='stable')
