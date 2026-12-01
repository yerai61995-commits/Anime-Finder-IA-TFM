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

def literal(df, consulta):
    q=normalizar(consulta.strip())
    if not q: return df.copy()
    mask=np.ones(len(df),dtype=bool)
    for t in q.split(): mask &= df['_literal'].str.contains(t,regex=False).to_numpy()
    r=df.loc[mask].copy()
    r['_exacto']=r['title'].map(normalizar).eq(q)
    r['_titulo']=r['title'].map(normalizar).str.contains(q,regex=False)
    return r.sort_values(['_exacto','_titulo','title'],ascending=[False,False,True])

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
