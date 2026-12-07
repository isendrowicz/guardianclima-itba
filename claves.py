import os

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

CARPETA = os.path.dirname(os.path.abspath(__file__))

VALOR_DE_EJEMPLO = "tu_api_key_aqui"

def cargar_env():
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
