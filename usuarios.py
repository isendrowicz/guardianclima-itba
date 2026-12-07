# usuarios.py
# Manejo de usuarios (SIMULACIÓN educativa).
# Los usuarios se guardan en usuarios_simulados.csv con el formato:
#   username,password_simulada
# ATENCIÓN: la contraseña se guarda en TEXTO PLANO, solo para este ejercicio.
# En una app real se guardaría un hash (ver opción 5 "Acerca de...").

import csv
import os

CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_USUARIOS = os.path.join(CARPETA, "usuarios_simulados.csv")

# Caracteres que contamos como "especiales" para la contraseña
ESPECIALES = "!@#$%^&*()-_=+[]{};:,.<>?/|~"

LARGO_MINIMO = 8


def asegurar_archivo_usuarios():
    # Si el archivo no existe (o está vacío), lo crea con la fila de títulos.
    # Devuelve True si el archivo quedó listo, False si hubo un problema.
    try:
        if not os.path.exists(ARCHIVO_USUARIOS) or os.path.getsize(ARCHIVO_USUARIOS) == 0:
            archivo = open(ARCHIVO_USUARIOS, "w", newline="", encoding="utf-8")
            escritor = csv.writer(archivo)
            escritor.writerow(["username", "password_simulada"])
            archivo.close()
        return True
    except OSError as error:
        print(f"No se pudo crear o abrir usuarios_simulados.csv: {error}")
        return False


def leer_usuarios():
    # Lee el CSV y devuelve una lista de pares [username, password].
    # Si hay algún problema devuelve una lista vacía.
    usuarios = []
    if not asegurar_archivo_usuarios():
        return usuarios
    try:
        archivo = open(ARCHIVO_USUARIOS, "r", newline="", encoding="utf-8")
        lector = csv.reader(archivo)
        for fila in lector:
            # Salteamos filas incompletas y la fila de títulos
            if len(fila) < 2:
                continue
            if fila[0] == "username":
                continue
            usuarios.append([fila[0], fila[1]])
        archivo.close()
    except (OSError, csv.Error) as error:
        print(f"No se pudo leer usuarios_simulados.csv: {error}")
    return usuarios


def usuario_existe(nombre):
    # Revisa si el nombre ya está registrado (sin importar mayúsculas)
    for par in leer_usuarios():
        if par[0].lower() == nombre.lower():
            return True
    return False


def validar_contrasena(contrasena):
    # Revisa la contraseña con 5 criterios de seguridad.
    # Devuelve dos listas: las reglas que NO cumple y las recomendaciones.
    # Si las dos listas están vacías, la contraseña es válida.
    reglas_incumplidas = []
    recomendaciones = []

    tiene_mayuscula = False
    tiene_minuscula = False
    tiene_numero = False
    tiene_especial = False

    # Recorremos la contraseña letra por letra
    for caracter in contrasena:
        if caracter.isupper():
            tiene_mayuscula = True
        elif caracter.islower():
            tiene_minuscula = True
        elif caracter.isdigit():
            tiene_numero = True
        elif caracter in ESPECIALES:
            tiene_especial = True

    if len(contrasena) < LARGO_MINIMO:
        reglas_incumplidas.append(f"tener al menos {LARGO_MINIMO} caracteres")
        recomendaciones.append(f"usar {LARGO_MINIMO} caracteres o más (una frase larga es una buena idea)")
    if not tiene_mayuscula:
        reglas_incumplidas.append("tener una letra mayúscula")
        recomendaciones.append("agregar al menos una letra mayúscula (A-Z)")
    if not tiene_minuscula:
        reglas_incumplidas.append("tener una letra minúscula")
        recomendaciones.append("agregar al menos una letra minúscula (a-z)")
    if not tiene_numero:
        reglas_incumplidas.append("tener un número")
        recomendaciones.append("agregar al menos un número (0-9)")
    if not tiene_especial:
        reglas_incumplidas.append("tener un carácter especial")
        recomendaciones.append("agregar un símbolo como ! @ # $ % & * ?")

    return reglas_incumplidas, recomendaciones


def armar_mensaje_contrasena(reglas_incumplidas, recomendaciones):
    # Arma el mensaje con el formato que pide la consigna
    texto_reglas = ", ".join(reglas_incumplidas)
    texto_recomendaciones = "; ".join(recomendaciones)
    mensaje = f"Tu contraseña no cumple con: {texto_reglas}.\n"
    mensaje = mensaje + f"Para una más segura, considera usar: {texto_recomendaciones}."
    return mensaje


def guardar_usuario(nombre, contrasena):
    # Agrega una fila nueva al CSV. Devuelve True si se pudo guardar.
    if not asegurar_archivo_usuarios():
        return False
    try:
        archivo = open(ARCHIVO_USUARIOS, "a", newline="", encoding="utf-8")
        escritor = csv.writer(archivo)
        escritor.writerow([nombre, contrasena])
        archivo.close()
        return True
    except OSError as error:
        print(f"No se pudo guardar el usuario: {error}")
        return False


def verificar_credenciales(nombre, contrasena):
    # Compara usuario y contraseña con los del CSV.
    # Si son correctos devuelve el nombre de usuario tal como está guardado.
    # Si no, devuelve None.
    for par in leer_usuarios():
        if par[0].lower() == nombre.lower() and par[1] == contrasena:
            return par[0]
    return None
