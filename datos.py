# datos.py
# Este archivo guarda y lee los gastos, hace los cálculos
# y crea los gráficos.

import csv
import os
import datetime

import matplotlib

# Si no hay pantalla (por ejemplo en algunos servidores),
# usamos un modo que solo guarda la imagen y no intenta abrir una ventana.
if os.environ.get("DISPLAY", "") == "":
    matplotlib.use("Agg")

import matplotlib.pyplot as plt

# Los archivos se guardan en la misma carpeta que el programa.
carpeta_del_programa = os.path.dirname(os.path.abspath(__file__))
archivo_gastos = os.path.join(carpeta_del_programa, "gastos.csv")

# Lista de categorías permitidas. El usuario elige de esta lista
# para que los datos queden ordenados y se puedan graficar bien.
categorias = [
    "Alimentación",
    "Transporte",
    "Vivienda",
    "Educación",
    "Ocio",
    "Salud",
    "Otros",
]


def asegurar_archivo_gastos():
    # Si el archivo de gastos no existe, lo crea con la fila de títulos.
    if not os.path.exists(archivo_gastos):
        archivo = open(archivo_gastos, "w", newline="", encoding="utf-8")
        escritor = csv.writer(archivo)
        escritor.writerow(["fecha", "categoria", "monto", "descripcion", "usuario"])
        archivo.close()


def limpiar_texto(texto):
    # Saca espacios de los costados.
    # Si el texto empieza con =, +, - o @, se los quitamos.
    # Eso evita un problema de seguridad llamado "inyección CSV":
    # si alguien abre el archivo en Excel, esas fórmulas podrían ejecutarse.
    if texto is None:
        return ""
    texto = str(texto).strip()
    while len(texto) > 0 and texto[0] in ["=", "+", "-", "@"]:
        texto = texto[1:]
        texto = texto.strip()
    return texto


def validar_fecha(texto):
    # Revisa que la fecha esté en formato AAAA-MM-DD.
    # Si está bien, devuelve la fecha en ese mismo formato.
    # Si no, devuelve None.
    texto = texto.strip()
    try:
        fecha = datetime.datetime.strptime(texto, "%Y-%m-%d")
        return fecha.strftime("%Y-%m-%d")
    except ValueError:
        return None


def validar_monto(texto):
    # Revisa que el monto sea un número mayor que 0.
    # Acepta coma o punto como decimal (1500,50 o 1500.50).
    # Si está bien, devuelve el número. Si no, devuelve None.
    texto = texto.strip()
    texto = texto.replace(",", ".")
    try:
        monto = float(texto)
    except ValueError:
        return None
    if monto <= 0:
        return None
    return monto


def categoria_valida(nombre_categoria):
    # Devuelve True si la categoría está en la lista permitida.
    for categoria in categorias:
        if categoria == nombre_categoria:
            return True
    return False


def guardar_gasto(fecha, categoria, monto, descripcion, usuario):
    # Agrega una fila nueva al archivo CSV de gastos.
    asegurar_archivo_gastos()
    descripcion = limpiar_texto(descripcion)
    if descripcion == "":
        descripcion = "Sin descripción"
    archivo = open(archivo_gastos, "a", newline="", encoding="utf-8")
    escritor = csv.writer(archivo)
    # Guardamos el monto con 2 decimales, como se suele mostrar el dinero.
    escritor.writerow([fecha, categoria, "{:.2f}".format(monto), descripcion, usuario])
    archivo.close()


def leer_gastos_de_usuario(usuario):
    # Lee el CSV y devuelve solo los gastos de este usuario.
    # Cada gasto es un diccionario con fecha, categoria, monto, descripcion y usuario.
    # Así un usuario no puede ver los gastos de otro.
    asegurar_archivo_gastos()
    gastos = []
    archivo = open(archivo_gastos, "r", newline="", encoding="utf-8")
    lector = csv.DictReader(archivo)
    for fila in lector:
        if fila["usuario"] == usuario:
            gasto = {
                "fecha": fila["fecha"],
                "categoria": fila["categoria"],
                "monto": float(fila["monto"]),
                "descripcion": fila["descripcion"],
                "usuario": fila["usuario"],
            }
            gastos.append(gasto)
    archivo.close()
    return gastos


def calcular_total(gastos):
    # Suma todos los montos de la lista de gastos.
    total = 0
    for gasto in gastos:
        total = total + gasto["monto"]
    return total


def calcular_promedio(gastos):
    # Promedio = total dividido la cantidad de gastos.
    if len(gastos) == 0:
        return 0
    return calcular_total(gastos) / len(gastos)


def total_por_categoria(gastos):
    # Devuelve un diccionario: clave = categoría, valor = suma de montos.
    totales = {}
    for categoria in categorias:
        totales[categoria] = 0
    for gasto in gastos:
        categoria = gasto["categoria"]
        if categoria in totales:
            totales[categoria] = totales[categoria] + gasto["monto"]
        else:
            totales[categoria] = gasto["monto"]
    return totales


def mes_de_fecha(fecha):
    # De una fecha "2026-03-15" se queda con "2026-03" (año y mes).
    return fecha[0:7]


def total_por_mes(gastos):
    # Devuelve un diccionario: clave = año-mes (AAAA-MM), valor = suma.
    totales = {}
    for gasto in gastos:
        mes = mes_de_fecha(gasto["fecha"])
        if mes in totales:
            totales[mes] = totales[mes] + gasto["monto"]
        else:
            totales[mes] = gasto["monto"]
    return totales


def meses_ordenados(totales_mensuales):
    # Devuelve la lista de meses ordenados de más viejo a más nuevo.
    lista_meses = []
    for mes in totales_mensuales:
        lista_meses.append(mes)
    lista_meses.sort()
    return lista_meses


def armar_grafico_categorias(gastos):
    # Crea un gráfico de barras con el total gastado en cada categoría.
    # Devuelve la figura de matplotlib (para mostrarla en la pantalla)
    # o None si no hay datos para graficar.
    if len(gastos) == 0:
        return None
    totales = total_por_categoria(gastos)
    nombres = []
    valores = []
    for categoria in categorias:
        if totales[categoria] > 0:
            nombres.append(categoria)
            valores.append(totales[categoria])
    if len(nombres) == 0:
        return None

    figura = plt.figure(figsize=(9, 5))
    plt.bar(nombres, valores, color="#2E86AB")
    plt.title("Gasto por categoría")
    plt.xlabel("Categoría")
    plt.ylabel("Monto ($)")
    plt.xticks(rotation=30, ha="right")
    figura.tight_layout()
    return figura


def armar_grafico_meses(gastos):
    # Crea un gráfico de líneas con el total gastado en cada mes.
    # Devuelve la figura de matplotlib, o None si no hay datos.
    if len(gastos) == 0:
        return None
    totales = total_por_mes(gastos)
    meses = meses_ordenados(totales)
    valores = []
    for mes in meses:
        valores.append(totales[mes])
    if len(meses) == 0:
        return None

    figura = plt.figure(figsize=(9, 5))
    plt.plot(meses, valores, marker="o", color="#C73E1D")
    plt.title("Gasto por mes")
    plt.xlabel("Mes")
    plt.ylabel("Monto ($)")
    plt.xticks(rotation=30, ha="right")
    plt.grid(True, linestyle="--", alpha=0.4)
    figura.tight_layout()
    return figura


def guardar_grafico(figura, ruta):
    # Guarda una figura ya armada como imagen PNG.
    # Así el gráfico se puede ver en la página y también queda un archivo.
    if figura is None:
        return False
    figura.savefig(ruta, dpi=120)
    return True


def armar_fecha(meses_atras, dia, hoy):
    # Arma una fecha a partir de "hace X meses" y un día del mes.
    # Si ese día no existe (por ejemplo el 31 en febrero),
    # usa el último día de ese mes.
    # Si la fecha cae en el futuro, usa la fecha de hoy.
    mes = hoy.month - meses_atras
    anio = hoy.year
    while mes <= 0:
        mes = mes + 12
        anio = anio - 1

    if mes == 12:
        siguiente = datetime.date(anio + 1, 1, 1)
    else:
        siguiente = datetime.date(anio, mes + 1, 1)
    ultimo_dia = (siguiente - datetime.timedelta(days=1)).day
    if dia > ultimo_dia:
        dia = ultimo_dia

    fecha = datetime.date(anio, mes, dia)
    if fecha > hoy:
        fecha = hoy
    return fecha


def cargar_datos_ejemplo(usuario):
    # Carga gastos de ejemplo de varios meses para este usuario.
    # Están marcados como "DATO DE EJEMPLO" en la descripción
    # para no confundirlos con gastos reales.
    # Devuelve cuántos gastos se agregaron.
    hoy = datetime.date.today()

    # Cada ítem es: meses atrás, día, categoría, monto, descripción corta.
    # Hay datos de 5 meses para que la predicción de IA se pueda probar.
    base = [
        (4, 5, "Alimentación", 18200.00, "Supermercado"),
        (4, 12, "Transporte", 4500.00, "Carga de SUBE"),
        (4, 18, "Ocio", 8000.00, "Cine"),
        (4, 25, "Vivienda", 35000.00, "Expensas"),
        (3, 4, "Alimentación", 21000.00, "Supermercado"),
        (3, 9, "Transporte", 4800.00, "Carga de SUBE"),
        (3, 15, "Salud", 12000.00, "Farmacia"),
        (3, 22, "Educación", 15000.00, "Libros"),
        (3, 28, "Vivienda", 35000.00, "Expensas"),
        (2, 6, "Alimentación", 19500.00, "Supermercado"),
        (2, 11, "Transporte", 5200.00, "Carga de SUBE"),
        (2, 16, "Ocio", 9500.00, "Salida"),
        (2, 20, "Otros", 3000.00, "Regalo"),
        (2, 27, "Vivienda", 36000.00, "Expensas"),
        (1, 3, "Alimentación", 23000.00, "Supermercado"),
        (1, 8, "Transporte", 5100.00, "Carga de SUBE"),
        (1, 14, "Salud", 7000.00, "Consulta"),
        (1, 21, "Educación", 9000.00, "Curso online"),
        (1, 26, "Vivienda", 36000.00, "Expensas"),
        (0, 2, "Alimentación", 24000.00, "Supermercado"),
        (0, 7, "Transporte", 5300.00, "Carga de SUBE"),
        (0, 15, "Ocio", 11000.00, "Streaming y salidas"),
        (0, 20, "Vivienda", 37000.00, "Expensas"),
    ]

    cantidad = 0
    for item in base:
        meses_atras = item[0]
        dia = item[1]
        categoria = item[2]
        monto = item[3]
        descripcion_corta = item[4]
        fecha = armar_fecha(meses_atras, dia, hoy)
        descripcion = "DATO DE EJEMPLO - " + descripcion_corta
        guardar_gasto(fecha.strftime("%Y-%m-%d"), categoria, monto, descripcion, usuario)
        cantidad = cantidad + 1
    return cantidad
