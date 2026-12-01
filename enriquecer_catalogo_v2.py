"""Segundo piloto: recuperar argumentos usando IDs y alias. No modifica el piloto 1.
Todas las asociaciones son propuestas para revisión humana, no datos aprobados.
Ejecutar desde Anime_Finder_IA_V2 con el entorno Python existente.
"""
import argparse
import csv
import json
import re
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = Path(__file__).resolve().parent / 'datos_privados'
UA = 'AnimeFinderIA-TFM/2.0 (academic pilot; https://github.com/yerai61995-commits)'
MIN_ARGUMENTO = 50
MAL = re.compile(r'^https?://(?:www\.)?myanimelist\.net/anime/(\d+)(?:/|$)')
SEASON = re.compile(r'\s*(?:[:\-–]\s*)?(?:\d+(?:st|nd|rd|th)\s+season|season\s+\d+|saison\s+\d+|temporada\s+\d+)(?:\s+part\s+\d+)?\s*$', re.I)
ANIME = re.compile(r'\banime\b|\banimaci[oó]n\b|\banimated\s+(?:television|tv|series|film)\b|\bserie animada\b', re.I)
HEAD = re.compile(r'^\s*(={2,6})[ \t]*([^=\n]+?)[ \t]*\1[ \t]*$', re.M)
ARGUMENTOS = {'plot','synopsis','premise','setting','story','argumento','sinopsis','trama','premisa','ambientacion','resumen de la trama','plot summary','storyline'}


def norm(s):
    s = unicodedata.normalize('NFKD', str(s)).casefold()
    return ' '.join(re.findall(r'[^\W_]+', ''.join(c for c in s if not unicodedata.combining(c))))


def guardar(path, obj):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(path)


def leer(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def catalogar(catalogo):
    indice = defaultdict(list)
    for r in catalogo:
        ids = {m.group(1) for u in r.get('sources', []) if (m := MAL.match(u))}
        for i in ids:
            indice[i].append(r)
    return indice


def alias_catalogo(r):
    # Solo alias del catálogo, sin inventar traducciones. Se eliminan siglas muy cortas.
    titulo = r['title']
    lista = [titulo] + [s for s in r.get('synonyms', []) if isinstance(s, str)]
    unicos = {}
    for s in lista:
        s = s.strip().replace('|', ' ')
        if not s or len(s) > 180 or ':' in s[:1]:
            continue
        if s != titulo and (len(norm(s)) < 5 or not any('LATIN' in unicodedata.name(c, '') for c in s)):
            continue
        unicos.setdefault(norm(s), s)
    # Prioridad al título original y después a alias latinos legibles de longitud moderada.
    otros = [s for s in unicos.values() if s != titulo]
    otros.sort(key=lambda s: (not s.isascii(), not (6 <= len(s) <= 65), len(s)))
    exactos = [titulo] + otros[:9]
    bases = [SEASON.sub('', s).strip() for s in exactos if SEASON.search(s)]
    # Los nombres base nunca se consideran identificaciones de temporada.
    return list(dict.fromkeys(exactos + [s for s in bases if len(s) >= 5]))


def narracion(texto):
    partes = list(HEAD.finditer(texto))
    intro = texto[:partes[0].start()] if partes else texto
    seleccion = []
    for i, h in enumerate(partes):
        if norm(h.group(2)) not in ARGUMENTOS:
            continue
        nivel = len(h.group(1))
        fin = next((p.start() for p in partes[i+1:] if len(p.group(1)) <= nivel), len(texto))
        bloque = HEAD.sub(' ', texto[h.end():fin])
        seleccion.append(bloque)
    return ' '.join(intro.split()[:250]), ' '.join(' '.join(seleccion).split()[:550])


class Wiki:
    def __init__(self, session):
        self.session = session
        self.cache = {}

    def pedir(self, lang, params):
        time.sleep(1)
        r = self.session.get(f'https://{lang}.wikipedia.org/w/api.php', params={
            'action': 'query', 'format': 'json', 'formatversion': 2, 'maxlag': 5, **params}, timeout=60)
        r.raise_for_status()
        d = r.json()
        if 'error' in d:
            raise RuntimeError(str(d['error']))
        return d['query']

    def resolver(self, lang, titulos):
        """Resuelve títulos exactos y redirecciones oficiales en una petición."""
        if not titulos:
            return []
        q = self.pedir(lang, {'titles': '|'.join(titulos), 'redirects': 1, 'prop': 'info|pageprops', 'inprop': 'url'})
        cambios = {x['from']: x['to'] for k in ('normalized','redirects') for x in q.get(k, [])}
        pages = {p['title']: p for p in q.get('pages', [])}
        resultados = []
        vistos = set()
        for t in titulos:
            final = t
            pasos = set()
            while final in cambios and final not in pasos:
                pasos.add(final)
                final = cambios[final]
            p = pages.get(final)
            if not p or 'missing' in p or p.get('ns') != 0 or 'disambiguation' in p.get('pageprops', {}) or p['pageid'] in vistos:
                continue
            vistos.add(p['pageid'])
            resultados.append((t, p))
        return resultados

    def extraer(self, lang, page):
        clave = (lang, page['pageid'])
        if clave in self.cache:
            return self.cache[clave]
        q = self.pedir(lang, {'pageids': page['pageid'], 'prop': 'extracts|info|pageprops', 'inprop': 'url',
                              'explaintext': 1, 'exsectionformat': 'wiki'})
        p = q['pages'][0]
        texto = p.get('extract', '')
        intro, arg = narracion(texto)
        data = {'idioma': lang, 'titulo_wikipedia': p['title'], 'qid_articulo': p.get('pageprops', {}).get('wikibase_item'),
                'url': p.get('fullurl'), 'revision': p.get('lastrevid'),
                'url_revision': f'https://{lang}.wikipedia.org/w/index.php?oldid={p.get("lastrevid")}',
                'introduccion': intro, 'argumento': arg, 'palabras_argumento': len(arg.split()),
                'evidencia_anime': bool(ANIME.search(intro)),
                'licencia_texto_general': 'CC BY-SA 4.0 (revisar excepciones de la página)',
                'fecha_extraccion_utc': datetime.now(timezone.utc).isoformat()}
        self.cache[clave] = data
        return data


def es_util(d):
    return (len(d.get('argumento', '').split()) >= MIN_ARGUMENTO and
            bool(ANIME.search(d.get('introduccion', ''))) and
            not d.get('titulo_wikipedia', '').startswith(('Anexo:', 'List of ')))


def propuesta(d, metodo, titulo_consultado, ids):
    p = dict(d)
    qid = p.get('qid_articulo') or p.get('qid')
    p['qid_articulo'] = qid
    p['metodo'] = metodo
    p['titulo_consultado'] = titulo_consultado
    p['coincide_qid_piloto1'] = bool(qid and qid in ids)
    p['palabras_argumento'] = len(p.get('argumento', '').split())
    p['alcance'] = 'obra/franquicia o adaptación; temporada no verificada'
    p['estado'] = 'pendiente_revision_narrativa'
    return p


def procesar(wiki, fila, r, previo, mapa):
    mal = fila['id_mal']
    base = {'id_mal': mal, 'titulo_catalogo': r['title'], 'grupo': fila['grupo'],
            'estado_catalogo': r['status'], 'estado_piloto1': previo.get('estado'), 'qid_piloto1': previo.get('qid'),
            'aprobado': False}
    if r['status'] not in {'FINISHED','ONGOING'}:
        return {**base, 'estado': 'excluido_no_estrenado_o_desconocido', 'motivo': 'Estado del catálogo original'}
    ids = mapa.get(mal, {})
    if es_util(previo):
        return {**previo, **base, **propuesta(previo, 'reutilizacion_piloto1', previo['titulo_wikipedia'], ids), 'aprobado': False}
    aliases = alias_catalogo(r)
    intentos = []
    # Primero enlaces existentes que no sean anexos; después títulos/alias exactos.
    for lang in ('es', 'en'):
        directos = [p[lang] for p in ids.values() if lang in p and not p[lang].startswith(('Anexo:', 'List of '))]
        titulos = list(dict.fromkeys(directos + aliases))
        candidatos = wiki.resolver(lang, titulos)
        # Máximo 5 páginas por idioma para mantener acotadas las consultas.
        for t, p in candidatos[:5]:
            d = wiki.extraer(lang, p)
            util = es_util(d)
            intentos.append({'idioma': lang, 'titulo_consultado': t, 'titulo_wikipedia': d['titulo_wikipedia'],
                             'qid': d['qid_articulo'], 'palabras_argumento': d['palabras_argumento'],
                             'evidencia_anime': d['evidencia_anime'], 'util': util})
            if util:
                metodo = 'sitelink_qid' if t in directos and d['qid_articulo'] in ids else 'titulo_alias_o_redireccion'
                return {**base, **propuesta(d, metodo, t, ids), 'intentos': intentos}
    return {**base, 'estado': 'sin_argumento_util', 'motivo': 'No se encontró argumento suficiente en los títulos consultados', 'intentos': intentos}


def exportar(out, datos):
    cols = ['id_mal','titulo_catalogo','grupo','estado_catalogo','estado_piloto1','estado','metodo','idioma','titulo_wikipedia','qid_piloto1','qid_articulo','coincide_qid_piloto1','palabras_argumento','url_revision','alcance','aprobado','motivo']
    with (out / 'registro_revision.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader(); w.writerows(datos.values())
    print('Estados:', dict(Counter(r['estado'] for r in datos.values())), flush=True)
    utiles = [r for r in datos.values() if r['estado'] == 'pendiente_revision_narrativa']
    print('Propuestas con argumento:', len(utiles), flush=True)
    print('Artículos únicos (idioma y título):', len({(r['idioma'],r['titulo_wikipedia']) for r in utiles}), flush=True)
    print('Aprobados automáticamente: 0', flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--solo-auditoria', action='store_true', help='Comprobar el piloto y los estados sin usar internet')
    args = parser.parse_args()
    anterior = BASE / 'enriquecimiento_piloto'
    with (anterior / 'candidatos.csv').open(encoding='utf-8-sig', newline='') as f:
        filas = list(csv.DictReader(f))
    previo = leer(anterior / 'catalogo_enriquecido.json')
    mapa = leer(anterior / 'mapa_wikidata.json')
    indice = catalogar(leer(BASE / 'catalogo_animes.json'))
    assert len(filas) == len({f['id_mal'] for f in filas}), 'Candidatos duplicados'
    assert all(len(indice[f['id_mal']]) == 1 for f in filas), 'Identificadores ausentes o duplicados en catálogo'
    print('Candidatos originales:', len(filas), flush=True)
    print('Estados del catálogo:', dict(Counter(indice[f['id_mal']][0]['status'] for f in filas)), flush=True)
    print('Argumentos en piloto 1:', sum(bool(r.get('argumento','').strip()) for r in previo.values()), flush=True)
    if args.solo_auditoria:
        return
    out = BASE / 'enriquecimiento_piloto_v2'; out.mkdir(parents=True, exist_ok=True)
    ruta = out / 'catalogo_enriquecido_v2.json'
    datos = leer(ruta) if ruta.exists() else {}
    with requests.Session() as s:
        s.headers.update({'User-Agent': UA, 'Accept': 'application/json'})
        wiki = Wiki(s)
        try:
            for f in filas:
                mal = f['id_mal']
                if mal in datos:
                    continue
                datos[mal] = procesar(wiki, f, indice[mal][0], previo.get(mal, {}), mapa)
                guardar(ruta, datos)
                print(f'{len(datos)}/{len(filas)} | {f["titulo_catalogo"]} | {datos[mal]["estado"]}', flush=True)
        except (requests.RequestException, RuntimeError) as e:
            print('Interrumpido por la API:', e, '\nProgreso conservado; respetar Retry-After si existe antes de reanudar.', flush=True)
        finally:
            exportar(out, datos)
            print(f'Procesados: {len(datos)}/{len(filas)}. Carpeta: {out}', flush=True)


if __name__ == '__main__':
    main()
