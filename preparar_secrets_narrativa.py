"""Prepara localmente el argumento narrativo para Secrets de Streamlit Cloud.

NO modifica perfiles, modelos ni el archivo privado original.
NO envía datos a Internet. El destino .streamlit/secrets.toml está ignorado.
Revisar derechos de las fuentes antes de alojar textos derivados en la nube.
"""
from pathlib import Path
import base64
import zlib
import tomllib

RAIZ = Path(__file__).resolve().parent
ORIGEN = RAIZ / "datos_privados" / "enriquecimiento_500" / "catalogo_enriquecido_500.json"
DESTINO = RAIZ / ".streamlit" / "secrets.toml"


def main():
    if not ORIGEN.is_file():
        raise SystemExit("No se encontró el archivo original: " + str(ORIGEN))

    if not DESTINO.is_file():
        raise SystemExit(
            "No se encontró .streamlit/secrets.toml. Primero prepara los secretos "
            "del Laboratorio IA y consérvalos."
        )

    texto = DESTINO.read_text(encoding="utf-8-sig")
    try:
        datos = tomllib.loads(texto)
    except tomllib.TOMLDecodeError as error:
        raise SystemExit("El archivo actual de Secrets no es TOML válido: " + str(error))

    if "laboratorio" not in datos:
        raise SystemExit("Falta [laboratorio] en Secrets. No se realizará ningún cambio.")
    if "narrativa" in datos:
        raise SystemExit("Ya existe [narrativa]. No se sobrescribirá ese contenido.")

    bruto = ORIGEN.read_bytes()
    comprimido = zlib.compress(bruto, level=9)
    codificado = base64.b64encode(comprimido).decode("ascii")

    nuevo = texto.rstrip() + "\n\n[narrativa]\n" + (
        f'catalogo_zlib_base64 = "{codificado}"\n'
    )
    try:
        tomllib.loads(nuevo)
    except tomllib.TOMLDecodeError as error:
        raise SystemExit("El texto generado no es TOML válido: " + str(error))

    copia = DESTINO.with_suffix(".toml.bak")
    if copia.exists():
        raise SystemExit("Ya existe una copia .toml.bak. Guárdala antes de repetir.")
    copia.write_text(texto, encoding="utf-8")
    DESTINO.write_text(nuevo, encoding="utf-8")
    print("Preparada la sección [narrativa] en el Secrets local.")
    print("JSON original (bytes):", len(bruto))
    print("Texto comprimido codificado (caracteres):", len(codificado))
    print("Tamaño total de Secrets (bytes):", DESTINO.stat().st_size)
    print("Copia local de seguridad:", copia)
    print("El archivo original no se modificó.")
    print("Revisa las licencias y derechos de los argumentos antes de alojarlos.")
    print("NO subas Secrets ni el archivo .bak a GitHub.")
    print("Para transferir, actualiza Settings > Secrets de Streamlit Cloud")
    print("con el TOML completo, manteniendo [laboratorio]. No pegues solo [narrativa].")


if __name__ == "__main__":
    main()
