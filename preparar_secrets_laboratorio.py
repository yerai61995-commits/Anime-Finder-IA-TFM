"""Prepara SOLO en este ordenador los secretos del Laboratorio IA para Streamlit Cloud.

No publica datos, no realiza llamadas a red y nunca modifica los perfiles originales.
El resultado .streamlit/secrets.toml está excluido por .gitignore.
"""
from pathlib import Path
import base64

RAIZ = Path(__file__).resolve().parent
DATOS = RAIZ / "datos_privados"
SALIDA = RAIZ / ".streamlit" / "secrets.toml"
ARCHIVOS = (
    ("perfiles_npz_base64", DATOS / "perfiles_semanticos.npz"),
    ("metadata_json_base64", DATOS / "metadata_animes.json"),
)


def main():
    faltantes = [str(ruta) for _, ruta in ARCHIVOS if not ruta.is_file()]
    if faltantes:
        raise SystemExit(
            "No encuentro los datos locales originales:\n"
            + "\n".join(faltantes)
            + "\nNo se han creado secretos."
        )

    if SALIDA.exists():
        raise SystemExit(
            "Ya existe .streamlit/secrets.toml. No lo sobrescribo para proteger otros secretos."
        )

    lineas = [
        "# Copiar a Settings > Secrets de la app en Streamlit Cloud.",
        "# No subir este archivo a GitHub ni compartirlo.",
        "[laboratorio]",
    ]
    for clave, ruta in ARCHIVOS:
        dato = base64.b64encode(ruta.read_bytes()).decode("ascii")
        lineas.append(f'{clave} = "{dato}"')

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print("Configuración local creada:", SALIDA)
    print("Tamaño del archivo:", SALIDA.stat().st_size, "bytes")
    print("Abre el archivo en VS Code, copia su contenido en los Secrets de")
    print("Streamlit Cloud y pulsa Save. No hagas git add de este archivo.")
    print("Los textos de las transcripciones no se incluyen en esta configuración.")


if __name__ == "__main__":
    main()
