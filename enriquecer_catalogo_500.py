"""Piloto ampliado, 500 candidatos estrenados; conserva ambos pilotos.
Ejecutar desde V2. Los nuevos textos no se aprueban automáticamente.
"""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
import requests
import enriquecer_catalogo as p1
import enriquecer_catalogo_v2 as p2

BASE = Path(__file__).resolve().parent / "datos_privados"
GRUPOS = {
    "harem": {"harem", "female harem", "male harem", "reverse harem", "mixed gender harem"},
    "romance": {"romance"},
    "accion": {"action"},
    "fantasia": {"fantasy", "magic"},
    "isekai": {"isekai"},
    "comedia": {"comedy"},
    "drama": {"drama"},
    "misterio": {"mystery", "thriller"},
    "deportes": {"sports"},
    "ciencia_ficcion": {"science fiction", "sci-fi", "sci fi", "science-fiction"},
    "vida_cotidiana": {"slice of life"},
    "terror": {"horror"}
}
SECUELA = re.compile(r"\b(?:season|part|cour|final season|temporada)\s*\d*|\b\d+(?:st|nd|rd|th)\s+season\b", re.I)

def seleccionar(catalogo, anteriores, total=500):
    indice = p2.catalogar(catalogo)
    elegibles = []
    for mal, filas in indice.items():
        if len(filas) != 1:
            continue
        r = filas[0]
        tags = {str(t).casefold().strip() for t in r.get("tags", [])}
        if r.get("type") != "TV" or r.get("status") not in {"FINISHED", "ONGOING"} or tags & p1.ADULTO:
            continue
        if not tags:
            continue
        score = r.get("score.arithmeticGeometricMean")
        try:
            score = float(score)
            if not (0 <= score <= 100): score = -1
        except (ValueError, TypeError):
            score = -1
        elegibles.append((mal, r, tags, score))
    elegibles.sort(key=lambda t: (bool(SECUELA.search(t[1]["title"])), -t[3], int(t[0])))
    por_id = {x[0]: x for x in elegibles}
    seleccion = {}
    def agregar(x, grupo):
        mal, r, tags, score = x
        seleccion[mal] = {"id_mal":mal,"titulo_catalogo":r["title"],"grupo":grupo,"estado_catalogo":r["status"],"puntuacion_catalogo":score}
    for mal in anteriores:
        if mal in por_id:
            agregar(por_id[mal], "piloto_anterior")
    # Rotación temática: selección estratificada orientativa, no muestra aleatoria.
    colas = {g: iter([x for x in elegibles if x[2] & tags]) for g, tags in GRUPOS.items()}
    while len(seleccion) < total:
        antes = len(seleccion)
        for g, cola in colas.items():
            for x in cola:
                if x[0] not in seleccion:
                    agregar(x,g)
                    break
            if len(seleccion) >= total:
                break
        if len(seleccion) == antes:
            break
    for x in elegibles:
        if len(seleccion) >= total:
            break
        if x[0] not in seleccion:
            agregar(x,"general")
    return list(seleccion.values())

def csv_guardar(path, filas, columnas):
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f, fieldnames=columnas, extrasaction="ignore")
        w.writeheader(); w.writerows(filas)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--solo-seleccion",action="store_true")
    parser.add_argument("--max-nuevos",type=int,default=50,help="Máximo de candidatos nuevos por ejecución")
    args=parser.parse_args()
    if args.max_nuevos < 1:
        parser.error("--max-nuevos debe ser positivo")
    out=BASE/"enriquecimiento_500";out.mkdir(parents=True,exist_ok=True)
    anteriores=p2.leer(BASE/"enriquecimiento_piloto_v2"/"catalogo_enriquecido_v2.json")
    catalogo=p2.leer(BASE/"catalogo_animes.json")
    indice=p2.catalogar(catalogo)
    ruta=out/"candidatos.json"
    candidatos=p2.leer(ruta) if ruta.exists() else seleccionar(catalogo,anteriores)
    p2.guardar(ruta,candidatos)
    csv_guardar(out/"candidatos.csv",candidatos,["id_mal","titulo_catalogo","grupo","estado_catalogo","puntuacion_catalogo"])
    print("Candidatos:",len(candidatos),flush=True)
    print("Grupos:",dict(Counter(f["grupo"] for f in candidatos)),flush=True)
    if args.solo_seleccion: return
    rev_path=Path(__file__).resolve().parent/"revision_piloto_v2.csv"
    with rev_path.open(encoding="utf-8-sig",newline="") as f:
        revisiones={r["id_mal"]:r for r in csv.DictReader(f)}
    ruta_datos=out/"catalogo_enriquecido_500.json"
    datos=p2.leer(ruta_datos) if ruta_datos.exists() else {}
    for f in candidatos:
        mal=f["id_mal"]
        if mal in anteriores and mal not in datos:
            r=dict(anteriores[mal])
            r["revision_manual"]=revisiones.get(mal,{}).get("decision","sin_revision")
            r["origen_experimento"]="piloto2"
            r["aprobado"]=False
            datos[mal]=r
    p2.guardar(ruta_datos,datos)
    ruta_mapa=out/"mapa_wikidata.json"
    mapa=p2.leer(ruta_mapa) if ruta_mapa.exists() else {}
    pendientes=[f for f in candidatos if f["id_mal"] not in datos][:args.max_nuevos]
    with requests.Session() as sesion:
        sesion.headers.update({"User-Agent":p2.UA,"Accept":"application/json"})
        wiki=p2.Wiki(sesion)
        try:
            ids=[f["id_mal"] for f in pendientes if f["id_mal"] not in mapa]
            for i in range(0,len(ids),20):
                mapa.update(p1.consultar_mapa(sesion,ids[i:i+20]))
                p2.guardar(ruta_mapa,mapa)
            for f in pendientes:
                mal=f["id_mal"]
                r=p2.procesar(wiki,f,indice[mal][0],{},mapa)
                r["revision_manual"]="pendiente"
                r["origen_experimento"]="ampliacion_500"
                r["aprobado"]=False
                datos[mal]=r
                p2.guardar(ruta_datos,datos)
                print(f'{len(datos)}/{len(candidatos)} | {f["titulo_catalogo"]} | {r["estado"]}',flush=True)
        except (requests.RequestException,RuntimeError) as e:
            print("Interrupción de API; progreso guardado. Respetar Retry-After si existe.",e,flush=True)
        finally:
            cols=["id_mal","titulo_catalogo","estado","origen_experimento","revision_manual","idioma","titulo_wikipedia","qid_articulo","palabras_argumento","url_revision","alcance","aprobado"]
            csv_guardar(out/"registro_revision_500.csv",datos.values(),cols)
            print("Procesados:",len(datos),"/",len(candidatos),flush=True)
            print("Estados:",dict(Counter(r["estado"] for r in datos.values())),flush=True)
            print("Revisión:",dict(Counter(r.get("revision_manual","pendiente") for r in datos.values())),flush=True)
            print("Pendientes de extracción:",len(candidatos)-len(datos),flush=True)
if __name__=="__main__":
    main()
