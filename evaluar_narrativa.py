"""Comparación exploratoria del ranking V2, sin modificar la aplicación ni consultar APIs."""
from pathlib import Path
import numpy as np
import pandas as pd
from catalogo_v2 import preparar_catalogo, vocabulario, filtros, interpretar
from narrativa_v2 import cargar_propuestas, asociar_catalogo, calcular_vectores, ranking_narrativo
from motor import NOMBRE_MODELO

BASE = Path(__file__).resolve().parent
CONSULTAS = [
    ('Q1', 'Quiero un anime donde el protagonista comienza siendo débil, nunca se rinde y poco a poco se convierte en el más fuerte.'),
    ('Q2', 'Quiero un anime romántico donde varias chicas estén enamoradas del protagonista.'),
    ('Q3', 'Quiero un anime donde el protagonista renace en otro mundo lleno de magia y criaturas fantásticas.'),
    ('Q4', 'Quiero un anime de supervivencia en un mundo apocalíptico lleno de zombis.'),
    ('Q5', 'Quiero un anime de misterio psicológico con personajes inteligentes, estrategias y manipulación.'),
]


def evaluar(encoder, catalogo, propuestas):
    muestra = asociar_catalogo(catalogo, propuestas)
    seleccion = filtros(muestra)
    opciones = vocabulario(catalogo)
    textos = tuple(sorted({propuestas[x]['argumento'] for x in muestra['id_mal_narrativa']}))
    print(f'Muestra: {len(seleccion)} registros; {seleccion.qid_narrativa.nunique()} QID; {len(textos)} textos distintos.', flush=True)
    print('Calculando embeddings una sola vez...', flush=True)
    matriz = np.asarray(encoder.encode(list(opciones), batch_size=64, normalize_embeddings=True, show_progress_bar=True))
    perfiles = calcular_vectores(textos, encoder)
    vectores = encoder.encode([q for _, q in CONSULTAS], normalize_embeddings=True)
    filas = []
    for (id_q, consulta), vector in zip(CONSULTAS, vectores):
        sugeridas = interpretar(consulta)
        rankings = {}
        for nombre, solo in [('narrativa', False), ('etiquetas', True)]:
            r = ranking_narrativo(seleccion, propuestas, opciones, matriz @ vector, textos, None if solo else perfiles, vector, sugeridas, solo).copy()
            r['posicion'] = np.arange(1, len(r)+1)
            rankings[nombre] = r.set_index('qid_narrativa')
            print(f'{id_q} | {nombre}: ' + ' | '.join(r.title.head(5).astype(str)), flush=True)
        # Mismo universo de QID; conservar el representante de cada método.
        ids = set(rankings['narrativa'].head(5).index) | set(rankings['etiquetas'].head(5).index)
        for qid in sorted(ids):
            a = rankings['narrativa'].loc[qid]
            b = rankings['etiquetas'].loc[qid]
            filas.append({'consulta_id':id_q, 'consulta':consulta, 'qid':qid,
                'titulo_narrativa':a['title'], 'id_mal_narrativa':a['id_mal_narrativa'],
                'posicion_narrativa':int(a['posicion']), 'ranking_narrativa':round(float(a['ranking']),6),
                'titulo_etiquetas':b['title'], 'id_mal_etiquetas':b['id_mal_narrativa'],
                'posicion_etiquetas':int(b['posicion']), 'ranking_etiquetas':round(float(b['ranking']),6),
                'relevancia_obra_0_a_3':'', 'justificacion':''})
    return pd.DataFrame(filas)


def main():
    from sentence_transformers import SentenceTransformer
    datos = BASE / 'datos_privados'
    catalogo = preparar_catalogo(pd.read_json(datos / 'catalogo_animes.json'))
    propuestas, _ = cargar_propuestas(datos / 'enriquecimiento_500' / 'catalogo_enriquecido_500.json')
    encoder = SentenceTransformer(NOMBRE_MODELO, device='cpu')
    tabla = evaluar(encoder, catalogo, propuestas)
    salida = BASE / 'evaluacion_narrativa_v2.csv'
    tabla.to_csv(salida, index=False, encoding='utf-8-sig')
    print(f'\nGuardado: {salida}\n{len(tabla)} pares consulta-obra pendientes de valorar. No se calculan métricas de relevancia sin juicios.', flush=True)


if __name__ == '__main__':
    main()
