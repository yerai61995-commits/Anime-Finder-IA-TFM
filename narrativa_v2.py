"""Extensión experimental local. No cambia M1/M2/M3 ni consulta APIs."""
import json
import re
from pathlib import Path
import numpy as np
import pandas as pd
from catalogo_v2 import lista, ranking_semantico

RECHAZADOS = {'2904': 'Trilogía cinematográfica de Code Geass',
              '1575': 'Trilogía cinematográfica de Code Geass',
              '49926': 'Película en lugar del arco televisivo Mugen Train'}


def cargar_propuestas(ruta):
    datos = json.loads(Path(ruta).read_text(encoding='utf-8-sig'))
    propuestas = {}
    auditoria = []
    for id_mal, r in datos.items():
        id_mal = str(id_mal)
        texto = r.get('argumento') or ''
        razon = RECHAZADOS.get(id_mal)
        if razon is None and str(r.get('revision_manual', '')).startswith('rechazado'):
            razon = 'Rechazo previo'
        if razon is None and (r.get('estado') != 'pendiente_revision_narrativa' or len(texto.split()) < 50):
            razon = 'Sin argumento utilizable'
        if razon is None and not all(r.get(k) for k in ('qid_articulo', 'url_revision', 'titulo_wikipedia', 'idioma')):
            razon = 'Falta trazabilidad'
        if razon is None and r.get('estado_catalogo') not in ('FINISHED','ONGOING'):
            razon = 'Estado no elegible'
        if razon is None:
            propuestas[id_mal] = {k:r.get(k) for k in ('titulo_catalogo','qid_articulo','url_revision','url','titulo_wikipedia','idioma','revision','licencia_texto_general','argumento')}
        auditoria.append({'id_mal':id_mal,'titulo':r.get('titulo_catalogo'),'decision':'preseleccion_experimental' if razon is None else 'excluido','motivo':razon or 'Argumento disponible; alcance de obra, no temporada validada','qid':r.get('qid_articulo'),'url_revision':r.get('url_revision'),'revision_previa':r.get('revision_manual')})
    return propuestas, pd.DataFrame(auditoria)


def asociar_catalogo(catalogo, propuestas):
    filas=[]
    for idx, fuentes in catalogo['sources'].items():
        ids={m.group(1) for url in lista(fuentes) if (m:=re.fullmatch(r'https?://(?:www\.)?myanimelist\.net/anime/(\d+)/?(?:[?#].*)?',url))}
        if len(ids)!=1: continue
        id_mal=next(iter(ids))
        if id_mal not in propuestas: continue
        filas.append((idx,id_mal,propuestas[id_mal]['qid_articulo']))
    mapa=pd.DataFrame(filas,columns=['indice','id_mal_narrativa','qid_narrativa']).set_index('indice')
    return catalogo.join(mapa,how='inner')


def dividir_texto(texto, encoder):
    """División recursiva sin pérdida de palabras ni truncamiento del tokenizer."""
    palabras=texto.split()
    def dividir(partes):
        t=' '.join(partes)
        if len(encoder.tokenizer.encode(t,add_special_tokens=True,truncation=False,verbose=False))<=encoder.max_seq_length:
            return [t] if t else []
        if len(partes)<=1:
            raise ValueError('Palabra individual supera límite del modelo')
        n=len(partes)//2
        return dividir(partes[:n])+dividir(partes[n:])
    return dividir(palabras)


def calcular_vectores(textos, encoder):
    fragmentos=[]; rangos=[]
    for t in textos:
        inicio=len(fragmentos)
        fragmentos.extend(dividir_texto(t,encoder))
        rangos.append((inicio,len(fragmentos)))
    if not fragmentos: raise ValueError('No hay argumentos para codificar')
    matriz=np.asarray(encoder.encode(fragmentos,batch_size=32,normalize_embeddings=True,show_progress_bar=True),dtype=np.float32)
    perfiles=[]
    for a,b in rangos:
        v=matriz[a:b].mean(axis=0)
        n=np.linalg.norm(v)
        if not np.isfinite(n) or n<=0: raise ValueError('Perfil narrativo inválido')
        perfiles.append(v/n)
    return np.stack(perfiles)


def ranking_narrativo(seleccion, propuestas, etiquetas, similitudes, textos, matriz, vector, sugeridas=(), solo_etiquetas=False):
    resultado=ranking_semantico(seleccion,etiquetas,similitudes,sugeridas)
    if resultado.empty: return resultado
    lookup=dict(zip(textos,np.asarray(matriz)@vector)) if not solo_etiquetas else {}
    resultado['similitud_narrativa']=resultado['id_mal_narrativa'].map(lambda x:float(lookup[propuestas[x]['argumento']]) if not solo_etiquetas else np.nan)
    if not solo_etiquetas:
        resultado['ranking']=.65*resultado['similitud_narrativa']+.35*resultado['similitud']+resultado['bonificacion']
    resultado=resultado.sort_values(['ranking','title'],ascending=[False,True],kind='stable')
    # Una asociación por QID; diferentes adaptaciones con QID distinto pueden aparecer.
    return resultado.drop_duplicates('qid_narrativa')
