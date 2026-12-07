# claves.py
# Este archivo se ocupa de leer las API keys desde el archivo .env
# (así las claves nunca quedan escritas dentro del código).

import os

# Intentamos importar python-dotenv. Si no está instalado, no rompemos la app.
try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

# Carpeta donde está este archivo (ahí tiene que estar el .env)
CARPETA = os.path.dirname(os.path.abspath(__file__))

# Texto que trae el .env.example. Si alguien lo deja así, la clave no sirve.
VALOR_DE_EJEMPLO = "tu_api_key_aqui"


def cargar_env():
    # Lee el archivo .env (si existe) y carga sus valores
    if load_dotenv is None:
        print("Aviso: no está instalado python-dotenv, no se puede leer el .env.")
        print("Instalalo con: pip install -r requirements.txt")
        return
    ruta_env = os.path.join(CARPETA, ".env")
    if not os.path.exists(ruta_env):
        print("Aviso: no se encontró el archivo .env en la carpeta del programa.")
        print("Copiá .env.example con el nombre .env y escribí tus claves ahí.")
        return
    load_dotenv(ruta_env)


def leer_clave(nombre):
    # Devuelve la clave pedida (por ejemplo "OPENWEATHER_API_KEY").
    # Si no está configurada, muestra un mensaje claro y devuelve None.
    clave = os.getenv(nombre)
    if clave is None:
        clave = ""
    clave = clave.strip()
    if clave == "" or clave == VALOR_DE_EJEMPLO:
        print(f"No se encontró la clave {nombre}.")
        print("Para configurarla:")
        print("  1. Copiá el archivo .env.example y llamalo .env")
        print(f"  2. Abrí el .env y escribí tu clave real en la línea {nombre}=")
        print("  3. Guardá el archivo y volvé a abrir el programa.")
        print("(Mirá el README.md para ver cómo conseguir la clave).")
        return None
    return clave
