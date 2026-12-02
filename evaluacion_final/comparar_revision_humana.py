"""Comparación de juicios históricos IA y revisión del autor, sin sustituir el original."""
from pathlib import Path
import pandas as pd
from calcular_metricas_narrativa import calcular

BASE = Path(__file__).resolve().parent
G = 'relevancia_obra_0_a_3'
H = 'relevancia_humana_0_a_3'
KEY = ['consulta_id', 'qid']

def main():
    ia = pd.read_csv(BASE/'evaluacion_narrativa_valorada.csv')
    humano = pd.read_csv(BASE/'evaluacion_narrativa_humana.csv', dtype={H:'Int64'})
    assert len(ia)==len(humano)==44
    d=ia.merge(humano[KEY+[H,'estado']],on=KEY,how='outer',validate='one_to_one',indicator=True)
    assert d['_merge'].eq('both').all()
    assert d[G].isin([0,1,2,3]).all() and d[H].dropna().isin([0,1,2,3]).all()
    assert d.loc[d[H].isna(),'estado'].eq('no_se').all()
    assert d.loc[d[H].notna(),'estado'].eq('valorado_por_autor').all()
    conocidas=d[d[H].notna()].copy()
    completas=d.groupby('consulta_id')[H].apply(lambda s:s.notna().all())
    comunes=completas[completas].index
    # No se borra un resultado del ranking para tratar el dato ausente.
    # Comparación principal: consultas con TODOS sus juicios humanos disponibles.
    base=d[d.consulta_id.isin(comunes)].copy()
    detalles=[]; res=[]
    def evaluar(tabla,escenario,valorador):
        det,med=calcular(tabla)
        det.insert(0,'valorador',valorador);det.insert(0,'escenario',escenario)
        med.insert(0,'n_consultas',tabla.consulta_id.nunique());med.insert(0,'valorador',valorador);med.insert(0,'escenario',escenario)
        detalles.append(det);res.append(med)
    evaluar(ia,'historico_5','IA')
    evaluar(base,'comunes_4','IA')
    evaluar(base.assign(**{G:base[H].astype(int)}),'comunes_4','autor')
    # Sensibilidad: el juicio no conocido se prueba con todos los valores posibles.
    assert d[H].isna().sum()==1
    for supuesto in range(4):
        evaluar(d.assign(**{G:d[H].fillna(supuesto).astype(int)}),f'sensibilidad_Q1_nota_{supuesto}','autor_con_supuesto')
    detalle=pd.concat(detalles,ignore_index=True); resumen=pd.concat(res,ignore_index=True)
    acuerdo=conocidas[G].eq(conocidas[H]); binario=conocidas[G].ge(2).eq(conocidas[H].ge(2))
    c=conocidas.assign(acuerdo_exacto=acuerdo,acuerdo_binario=binario,diferencia=conocidas[H]-conocidas[G])
    stats=[]
    for etiqueta,grupo in [('Total',c),*list(c.groupby('consulta_id'))]:
        stats.append({'consulta':etiqueta,'n_valorados':len(grupo),'acuerdos_exactos':int(grupo.acuerdo_exacto.sum()),'acuerdos_binarios':int(grupo.acuerdo_binario.sum()),'proporcion_acuerdo_exacto':float(grupo.acuerdo_exacto.mean()),'proporcion_acuerdo_binario':float(grupo.acuerdo_binario.mean())})
    for tabla,nombre in [(detalle,'revision_humana_por_consulta.csv'),(resumen,'revision_humana_metricas.csv'),(pd.DataFrame(stats),'revision_humana_acuerdo.csv')]:
        tabla.to_csv(BASE/nombre,index=False,encoding='utf-8-sig',lineterminator='\n')
    print(pd.DataFrame(stats).to_string(index=False));print(resumen.to_string(index=False))

if __name__=='__main__':
    main()
