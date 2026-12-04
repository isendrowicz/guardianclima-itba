import hashlib
import os
import csv

carpeta_del_programa = os.path.dirname(os.path.abspath(__file__))
archivo_usuarios = os.path.join(carpeta_del_programa, "usuarios.csv")

largo_minimo_contrasena = 6

maximo_intentos = 3


def calcular_hash(contrasena):
    return hashlib.sha256(contrasena.encode()).hexdigest()


def asegurar_archivo_usuarios():
    if not os.path.exists(archivo_usuarios):
        archivo = open(archivo_usuarios, "w", newline="", encoding="utf-8")
        escritor = csv.writer(archivo)
        escritor.writerow(["usuario", "hash"])
        archivo.close()


def buscar_usuario(nombre):
    asegurar_archivo_usuarios()
    archivo = open(archivo_usuarios, "r", newline="", encoding="utf-8")
    lector = csv.DictReader(archivo)
    encontrado = None
    for fila in lector:
        if fila["usuario"] == nombre:
            encontrado = fila
            break
    archivo.close()
    return encontrado


def nombre_valido(nombre):
    if nombre is None:
        return False
    nombre = nombre.strip()
    if len(nombre) < 3:
        return False
    for caracter in nombre:
        es_letra_o_numero = caracter.isalnum()
        es_guion_bajo = caracter == "_"
        if not es_letra_o_numero and not es_guion_bajo:
            return False
    return True


def contrasena_valida(contrasena):
    if contrasena is None:
        return False
    if len(contrasena) < largo_minimo_contrasena:
        return False
    return True


def registrar_usuario(nombre, contrasena):
    nombre = nombre.strip()
    if not nombre_valido(nombre):
        return "El usuario debe tener al menos 3 caracteres y solo letras, números o guión bajo."
    if not contrasena_valida(contrasena):
        return "La contraseña debe tener al menos " + str(largo_minimo_contrasena) + " caracteres."
    if buscar_usuario(nombre) is not None:
        return "Ese nombre de usuario ya existe. Elegí otro."

    hash_contrasena = calcular_hash(contrasena)

    asegurar_archivo_usuarios()
    archivo = open(archivo_usuarios, "a", newline="", encoding="utf-8")
    escritor = csv.writer(archivo)
    escritor.writerow([nombre, hash_contrasena])
    archivo.close()
    return None


def verificar_usuario(nombre, contrasena):
    nombre = nombre.strip()
    fila = buscar_usuario(nombre)
    if fila is None:
        return False
    hash_guardado = fila["hash"]
    hash_ingresado = calcular_hash(contrasena)
    if hash_ingresado == hash_guardado:
        return True
    return False
