"""Piloto de enriquecimiento de Anime Finder IA V2. No modifica los datos de M1-M3."""
import argparse
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

BASE = Path(__file__).resolve().parent / 'datos_privados'
ADULTO = {'hentai', 'adult audience only', 'pornography'}
HAREM = {'harem', 'female harem', 'male harem', 'reverse harem', 'mixed gender harem'}
UA = 'AnimeFinderIA-TFM/1.0 (academic pilot; https://github.com/yerai61995-commits)'


def seleccionar(df):
    candidatos = []
    for r in df.to_dict('records'):
        tags = {t.strip().casefold() for t in (r['tags'] or []) if isinstance(t, str)}
        if r['type'] != 'TV' or tags & ADULTO:
            continue
        ids = {m.group(1) for url in (r['sources'] or [])
               if (m := re.match(r'^https?://(?:www\.)?myanimelist\.net/anime/(\d+)(?:/|$)', url))}
        if len(ids) != 1:
            continue
        candidatos.append({'id_mal': next(iter(ids)), 'titulo_catalogo': r['title'],
                           'puntuacion_catalogo': r['score.arithmeticGeometricMean'],
                           'harem': bool(tags & HAREM), 'romance': 'romance' in tags})
    c = pd.DataFrame(candidatos).sort_values(['puntuacion_catalogo', 'id_mal'], ascending=[False, True])
    # Excluir IDs que identifican varios registros: preferimos no asumir correspondencias.
    c = c[~c['id_mal'].duplicated(keep=False)]
    especial = pd.concat([c[c.harem & c.romance], c[c.harem | c.romance]]).drop_duplicates('id_mal').head(25)
    general = c[~c.id_mal.isin(especial.id_mal)].head(100-len(especial))
    return pd.concat([especial.assign(grupo='harem_romance'), general.assign(grupo='general')], ignore_index=True)


def pedir(session, url, params):
    # Peticiones secuenciales; ante límites o fallos de servidor, detener y conservar progreso.
    time.sleep(1)
    r = session.get(url, params=params, timeout=60)
    r.raise_for_status()
    datos = r.json()
    if 'error' in datos:
        raise RuntimeError(str(datos['error']))
    return datos


def consultar_mapa(session, ids):
    valores = ' '.join(json.dumps(str(i)) for i in ids)
    query = '''SELECT DISTINCT ?mal ?item ?site ?title WHERE {
      VALUES ?mal { ''' + valores + ''' }
      ?item wdt:P4086 ?mal .
      OPTIONAL {
        VALUES ?site { <https://es.wikipedia.org/> <https://en.wikipedia.org/> }
        ?article schema:about ?item ; schema:isPartOf ?site ; schema:name ?title .
      }
    }'''
    data = pedir(session, 'https://query.wikidata.org/sparql', {'query': query, 'format': 'json'})
    mapa = {str(i): {} for i in ids}
    for r in data['results']['bindings']:
        mal = r['mal']['value']
        qid = r['item']['value'].rsplit('/', 1)[-1]
        paginas = mapa[mal].setdefault(qid, {})
        if 'site' in r and 'title' in r:
            lang = 'es' if 'es.wikipedia.org' in r['site']['value'] else 'en'
            paginas[lang] = r['title']['value']
    return mapa


def narracion(texto):
    partes = re.split(r'(?m)^\s*(={2,6})\s*([^=\n]+?)\s*\1\s*$', texto)
    intro = ' '.join(partes[0].split()[:250])
    secciones = []
    for i in range(1, len(partes)-2, 3):
        titulo = partes[i+1].strip().casefold()
        if titulo in {'plot', 'synopsis', 'premise', 'setting', 'argumento', 'sinopsis', 'trama', 'ambientación', 'premisa'}:
            secciones.append(partes[i+2])
    argumento = ' '.join(' '.join(secciones).split()[:550])
    return intro, argumento


def extraer(session, idioma, titulo, qid):
    data = pedir(session, f'https://{idioma}.wikipedia.org/w/api.php', {
        'action': 'query', 'prop': 'extracts|info|pageprops', 'inprop': 'url',
        'explaintext': 1, 'exsectionformat': 'wiki', 'redirects': 1,
        'titles': titulo, 'format': 'json', 'formatversion': 2, 'maxlag': 5})
    pagina = data['query']['pages'][0]
    props = pagina.get('pageprops', {})
    if pagina.get('missing') or 'disambiguation' in props or props.get('wikibase_item') != qid:
        return None
    intro, argumento = narracion(pagina.get('extract', ''))
    if len((intro+' '+argumento).split()) < 50:
        return None
    return {'idioma': idioma, 'titulo_wikipedia': pagina['title'], 'url': pagina['fullurl'],
            'revision': pagina['lastrevid'], 'url_revision': f'https://{idioma}.wikipedia.org/w/index.php?oldid={pagina["lastrevid"]}',
            'introduccion': intro, 'argumento': argumento, 'licencia_texto_general': 'CC BY-SA 4.0 (revisar excepciones de la página)',
            'fecha_extraccion_utc': datetime.now(timezone.utc).isoformat()}


def guardar_json(path, datos):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--solo-seleccion', action='store_true')
    args = parser.parse_args()
    out = BASE / 'enriquecimiento_piloto'
    out.mkdir(parents=True, exist_ok=True)
    ruta_candidatos = out / 'candidatos.csv'
    if ruta_candidatos.exists():
        candidatos = pd.read_csv(ruta_candidatos, dtype={'id_mal': str})
    else:
        candidatos = seleccionar(pd.read_json(BASE / 'catalogo_animes.json'))
        candidatos.to_csv(ruta_candidatos, index=False)
    print(f'Candidatos: {len(candidatos)}', flush=True)
    print(candidatos.groupby('grupo').size().to_string(), flush=True)
    if args.solo_seleccion:
        return
    ruta_mapa = out / 'mapa_wikidata.json'
    mapa = json.loads(ruta_mapa.read_text(encoding='utf-8')) if ruta_mapa.exists() else {}
    ruta_resultados = out / 'catalogo_enriquecido.json'
    resultados = json.loads(ruta_resultados.read_text(encoding='utf-8')) if ruta_resultados.exists() else {}
    with requests.Session() as session:
        session.headers.update({'User-Agent': UA, 'Accept': 'application/json'})
        try:
            pendientes = [i for i in candidatos.id_mal if i not in mapa]
            for i in range(0, len(pendientes), 20):
                mapa.update(consultar_mapa(session, pendientes[i:i+20]))
                guardar_json(ruta_mapa, mapa)
                print(f'Identificadores consultados: {len(mapa)}', flush=True)
            for fila in candidatos.to_dict('records'):
                mal = fila['id_mal']
                if mal in resultados:
                    continue
                opciones = mapa[mal]
                r = {'id_mal': mal, 'titulo_catalogo': fila['titulo_catalogo'], 'grupo': fila['grupo']}
                if not opciones:
                    r['estado'] = 'sin_correspondencia'
                elif len(opciones) != 1:
                    r['estado'] = 'correspondencia_ambigua'
                else:
                    qid, paginas = next(iter(opciones.items()))
                    r['qid'] = qid
                    r['estado'] = 'sin_articulo_util'
                    for lang in ('es', 'en'):
                        if lang in paginas:
                            extracto = extraer(session, lang, paginas[lang], qid)
                            if extracto:
                                r.update(extracto)
                                r['estado'] = 'pendiente_revision'
                                break
                resultados[mal] = r
                guardar_json(ruta_resultados, resultados)
                print(f'{len(resultados)}/{len(candidatos)} | {fila["titulo_catalogo"]} | {r["estado"]}', flush=True)
        except (requests.RequestException, RuntimeError) as error:
            print(f'Proceso interrumpido: {error}. Progreso guardado; no insistir ante límites del servidor.', flush=True)
        finally:
            tabla = pd.DataFrame(list(resultados.values()))
            if not tabla.empty:
                columnas = [c for c in ['id_mal','titulo_catalogo','grupo','qid','estado','idioma','titulo_wikipedia','url_revision'] if c in tabla]
                tabla[columnas].to_csv(out / 'registro_enriquecimiento.csv', index=False)
                print(tabla['estado'].value_counts().to_string(), flush=True)
            print(f'Procesados: {len(resultados)}/{len(candidatos)}. Carpeta: {out}', flush=True)

if __name__ == '__main__':
    main()
