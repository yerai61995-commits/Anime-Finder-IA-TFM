"""Métricas exploratorias sobre el pool de top-5 de ambos rankings."""
from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent

def calcular(tabla):
    gcol = 'relevancia_obra_0_a_3'
    assert not tabla.duplicated(['consulta_id','qid']).any()
    assert tabla[gcol].notna().all() and tabla[gcol].isin([0,1,2,3]).all()
    filas=[]
    def dcg(g):
        g=np.asarray(g,dtype=float)
        return float(np.sum((2**g-1)/np.log2(np.arange(2,len(g)+2))))
    for q, grupo in tabla.groupby('consulta_id'):
        ideal=dcg(sorted(grupo[gcol],reverse=True)[:3])
        for metodo in ('narrativa','etiquetas'):
            pos='posicion_'+metodo
            top=grupo[grupo[pos]<=5].sort_values(pos)
            assert top[pos].tolist()==[1,2,3,4,5]
            notas=top[gcol].to_numpy()
            relevantes=np.flatnonzero(notas>=2)
            filas.append(dict(consulta_id=q,metodo=metodo,precision_3=float(np.mean(notas[:3]>=2)),hit_3=int(np.any(notas[:3]>=2)),mrr_5=1/(int(relevantes[0])+1) if len(relevantes) else 0.,ndcg_3=dcg(notas[:3])/ideal if ideal else 0.,pool_sin_relevantes=not np.any(grupo[gcol]>=2),idcg_3=ideal))
    detalle=pd.DataFrame(filas)
    columnas=['precision_3','hit_3','mrr_5','ndcg_3']
    return detalle, detalle.groupby('metodo')[columnas].mean().reset_index()

if __name__=='__main__':
    detalle,resumen=calcular(pd.read_csv(BASE/'evaluacion_narrativa_valorada.csv'))
    detalle.to_csv(BASE/'metricas_narrativa_por_consulta.csv',index=False,encoding='utf-8-sig')
    resumen.to_csv(BASE/'metricas_narrativa_resumen.csv',index=False,encoding='utf-8-sig')
    print(detalle.to_string(index=False));print(resumen.to_string(index=False))
