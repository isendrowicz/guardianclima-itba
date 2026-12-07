import csv
import datetime
import os

CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_HISTORIAL = os.path.join(CARPETA, "historial_global.csv")

COLUMNAS = [
    "NombreDeUsuario",
    "Ciudad",
    "FechaHora",
    "Temperatura_C",
    "Condicion_Clima",
    "Humedad_Porcentaje",
    "Viento_kmh",
]

def asegurar_archivo_historial():
    try:
        if not os.path.exists(ARCHIVO_HISTORIAL) or os.path.getsize(ARCHIVO_HISTORIAL) == 0:
            archivo = open(ARCHIVO_HISTORIAL, "w", newline="", encoding="utf-8")
            escritor = csv.writer(archivo)
            escritor.writerow(COLUMNAS)
            archivo.close()
        return True
    except OSError as error:
        print(f"No se pudo crear o abrir historial_global.csv: {error}")
        return False

def guardar_consulta(usuario, datos):
    if not asegurar_archivo_historial():
        return False
    fecha_hora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    fila = [
        usuario,
        datos["ciudad"],
        fecha_hora,
        datos["temperatura"],
        datos["condicion"],
        datos["humedad"],
        datos["viento_kmh"],
    ]
    try:
        archivo = open(ARCHIVO_HISTORIAL, "a", newline="", encoding="utf-8")
        escritor = csv.writer(archivo)
        escritor.writerow(fila)
        archivo.close()
        return True
    except OSError as error:
        print(f"No se pudo guardar la consulta en el historial: {error}")
        print("(Si el archivo está abierto en Excel, cerralo e intentá de nuevo).")
        return False

def leer_historial():
    filas = []
    if not asegurar_archivo_historial():
        return filas
    try:
        archivo = open(ARCHIVO_HISTORIAL, "r", newline="", encoding="utf-8")
        lector = csv.reader(archivo)
        for fila in lector:
            if len(fila) < 7:
                continue
            if fila[0] == "NombreDeUsuario":
                continue
            filas.append(fila)
        archivo.close()
    except (OSError, csv.Error) as error:
        print(f"No se pudo leer historial_global.csv: {error}")
    return filas

def sin_tildes(texto):
    texto = texto.lower().strip()
    con_tilde = "áéíóúüñ"
    sin_tilde = "aeiouun"
    for i in range(len(con_tilde)):
        texto = texto.replace(con_tilde[i], sin_tilde[i])
    return texto

def consultas_de_usuario_en_ciudad(usuario, ciudad):
    ciudad_buscada = sin_tildes(ciudad)
    candidatas = []
    numero = 0
    for fila in leer_historial():
        numero = numero + 1
        if fila[0].lower() != usuario.lower():
            continue
        if sin_tildes(fila[1]) != ciudad_buscada:
            continue
        candidatas.append((fila[2], numero, fila))
    candidatas.sort()
    resultado = []
    for item in candidatas:
        resultado.append(item[2])
    return resultado

def ultimas_consultas_de_usuario(usuario, cantidad):
    candidatas = []
    numero = 0
    for fila in leer_historial():
        numero = numero + 1
        if fila[0].lower() == usuario.lower():
            candidatas.append((fila[2], numero, fila))
    candidatas.sort()
    resultado = []
    for item in candidatas:
        resultado.append(item[2])
    if len(resultado) > cantidad:
        resultado = resultado[len(resultado) - cantidad:]
    return resultado

def ciudades_de_usuario(usuario):
    ciudades = []
    for fila in leer_historial():
        if fila[0].lower() == usuario.lower() and fila[1] not in ciudades:
            ciudades.append(fila[1])
    return ciudades

def a_numero(texto):
    try:
        return float(texto.replace(",", "."))
    except ValueError:
        return None

def calcular_estadisticas():
    filas = leer_historial()
    if len(filas) == 0:
        return None

    conteo = {}
    for fila in filas:
        ciudad = fila[1]
        if ciudad in conteo:
            conteo[ciudad] = conteo[ciudad] + 1
        else:
            conteo[ciudad] = 1

    ciudad_top = ""
    mayor = 0
    for ciudad in conteo:
        if conteo[ciudad] > mayor:
            mayor = conteo[ciudad]
            ciudad_top = ciudad

    suma = 0
    cantidad_validos = 0
    for fila in filas:
        temperatura = a_numero(fila[3])
        if temperatura is not None:
            suma = suma + temperatura
            cantidad_validos = cantidad_validos + 1
    promedio = None
    if cantidad_validos > 0:
        promedio = suma / cantidad_validos

    estadisticas = {
        "ciudad_top": ciudad_top,
        "consultas_ciudad_top": mayor,
        "total": len(filas),
        "promedio_temp": promedio,
    }
    return estadisticas
