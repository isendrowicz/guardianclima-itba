# seguridad.py
# Este archivo se encarga de registrar usuarios, iniciar sesión
# y proteger las contraseñas.

import hashlib
import os
import csv

# Guardamos el archivo de usuarios en la misma carpeta que el programa.
# Así no se pierde, aunque el programa se ejecute desde otro lugar.
carpeta_del_programa = os.path.dirname(os.path.abspath(__file__))
archivo_usuarios = os.path.join(carpeta_del_programa, "usuarios.csv")

# Cuántas veces se repite el cálculo del hash.
# Un número alto hace más lento (y más difícil) adivinar la contraseña.
cantidad_de_repeticiones = 100000

# Largo mínimo que aceptamos para una contraseña.
largo_minimo_contrasena = 6

# Cantidad máxima de intentos al iniciar sesión.
maximo_intentos = 3


def crear_sal():
    # Crea una "sal": 16 bytes aleatorios.
    # Sirve para que dos personas con la misma contraseña
    # no tengan el mismo valor guardado en el archivo.
    return os.urandom(16)


def calcular_hash(contrasena, sal):
    # Transforma la contraseña en un hash.
    # Un hash es un resultado de una sola dirección:
    # desde el hash no se puede recuperar la contraseña original.
    # pbkdf2_hmac mezcla la contraseña con la sal y repite el cálculo
    # muchas veces para que sea más costoso probar contraseñas a la fuerza.
    contrasena_en_bytes = contrasena.encode("utf-8")
    hash_en_bytes = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena_en_bytes,
        sal,
        cantidad_de_repeticiones,
    )
    return hash_en_bytes


def pasar_a_texto(datos_en_bytes):
    # Pasa bytes a texto hexadecimal (0-9 y a-f)
    # para poder guardarlos en un archivo de texto.
    return datos_en_bytes.hex()


def pasar_a_bytes(texto_hex):
    # Hace el camino inverso: de texto hexadecimal a bytes.
    return bytes.fromhex(texto_hex)


def asegurar_archivo_usuarios():
    # Si el archivo todavía no existe, lo crea con la fila de títulos.
    if not os.path.exists(archivo_usuarios):
        archivo = open(archivo_usuarios, "w", newline="", encoding="utf-8")
        escritor = csv.writer(archivo)
        escritor.writerow(["usuario", "sal", "hash"])
        archivo.close()


def buscar_usuario(nombre):
    # Busca un nombre de usuario en el archivo.
    # Si lo encuentra, devuelve un diccionario con usuario, sal y hash.
    # Si no lo encuentra, devuelve None (o sea, "nada").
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
    # Revisa que el nombre no esté vacío, tenga al menos 3 caracteres
    # y solo use letras, números o guión bajo.
    # Así evitamos espacios o comas que podrían romper el archivo CSV.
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
    # Revisa que la contraseña tenga el largo mínimo.
    if contrasena is None:
        return False
    if len(contrasena) < largo_minimo_contrasena:
        return False
    return True


def registrar_usuario(nombre, contrasena):
    # Registra un usuario nuevo.
    # Devuelve un texto de error si algo sale mal, o None si salió bien.
    # La contraseña NUNCA se guarda tal cual: se guarda la sal y el hash.
    nombre = nombre.strip()
    if not nombre_valido(nombre):
        return "El usuario debe tener al menos 3 caracteres y solo letras, números o guión bajo."
    if not contrasena_valida(contrasena):
        return "La contraseña debe tener al menos " + str(largo_minimo_contrasena) + " caracteres."
    if buscar_usuario(nombre) is not None:
        return "Ese nombre de usuario ya existe. Elegí otro."

    sal = crear_sal()
    hash_contrasena = calcular_hash(contrasena, sal)

    asegurar_archivo_usuarios()
    archivo = open(archivo_usuarios, "a", newline="", encoding="utf-8")
    escritor = csv.writer(archivo)
    escritor.writerow([nombre, pasar_a_texto(sal), pasar_a_texto(hash_contrasena)])
    archivo.close()
    return None


def verificar_usuario(nombre, contrasena):
    # Comprueba si el usuario y la contraseña son correctos.
    # Vuelve a calcular el hash con la sal que está guardada
    # y lo compara con el hash del archivo.
    nombre = nombre.strip()
    fila = buscar_usuario(nombre)
    if fila is None:
        return False
    sal = pasar_a_bytes(fila["sal"])
    hash_guardado = pasar_a_bytes(fila["hash"])
    hash_ingresado = calcular_hash(contrasena, sal)
    if hash_ingresado == hash_guardado:
        return True
    return False
