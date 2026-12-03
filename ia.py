# ia.py
# Este archivo usa una herramienta simple de Inteligencia Artificial
# para predecir el gasto del mes siguiente.

from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt

import datos


def predecir_proximo_mes(gastos):
    # Usa los totales de cada mes para predecir el total del mes que viene.
    # Necesita al menos 3 meses distintos de datos.
    # Si todo sale bien, devuelve un diccionario con ok=True y la predicción.
    # Si faltan datos, devuelve ok=False y un mensaje para la persona.

    totales = datos.total_por_mes(gastos)
    meses = datos.meses_ordenados(totales)

    if len(meses) < 3:
        return {
            "ok": False,
            "mensaje": "La predicción necesita gastos de al menos 3 meses distintos. Ahora hay " + str(len(meses)) + ". Podés cargar datos de ejemplo o agregar gastos de más meses.",
        }

    # valores_x es el número de orden del mes: 0, 1, 2, ...
    # Se escribe como lista de listas porque así lo pide scikit-learn.
    # valores_y es el total gastado en ese mes.
    valores_x = []
    valores_y = []
    numero = 0
    for mes in meses:
        valores_x.append([numero])
        valores_y.append(totales[mes])
        numero = numero + 1

    # LinearRegression busca la recta que mejor se acerca a los puntos.
    # Con esa recta se estima el valor del mes siguiente.
    modelo = LinearRegression()
    modelo.fit(valores_x, valores_y)

    # El próximo mes es el siguiente número de orden.
    # numero ya quedó un paso más adelante al terminar el bucle.
    proximo = modelo.predict([[numero]])
    prediccion = proximo[0]

    # Un gasto negativo no tiene sentido en este programa.
    if prediccion < 0:
        prediccion = 0

    # La pendiente indica si la recta sube o baja.
    # Si es positiva, los gastos vienen aumentando.
    pendiente = modelo.coef_[0]
    origen = modelo.intercept_

    return {
        "ok": True,
        "prediccion": prediccion,
        "cantidad_meses": len(meses),
        "meses": meses,
        "totales": totales,
        "pendiente": pendiente,
        "origen": origen,
    }


def armar_grafico_prediccion(resultado):
    # Dibuja los gastos reales de cada mes y la recta de la predicción.
    # El último punto de la recta punteada es el mes siguiente (la estimación).
    # Devuelve la figura, o None si el resultado no es una predicción válida.
    if resultado is None:
        return None
    if not resultado["ok"]:
        return None

    meses = resultado["meses"]
    x_reales = []
    y_reales = []
    numero = 0
    for mes in meses:
        x_reales.append(numero)
        y_reales.append(resultado["totales"][mes])
        numero = numero + 1

    # La recta se dibuja hasta el mes siguiente (un paso más).
    x_linea = []
    y_linea = []
    posicion = 0
    while posicion <= len(meses):
        valor = resultado["origen"] + resultado["pendiente"] * posicion
        if valor < 0:
            valor = 0
        x_linea.append(posicion)
        y_linea.append(valor)
        posicion = posicion + 1

    etiquetas = []
    for mes in meses:
        etiquetas.append(mes)
    etiquetas.append("Próximo")

    figura = plt.figure(figsize=(9, 5))
    plt.plot(x_reales, y_reales, marker="o", color="#2E86AB", label="Gasto real")
    plt.plot(
        x_linea,
        y_linea,
        marker="o",
        linestyle="--",
        color="#C73E1D",
        label="Tendencia y predicción",
    )
    plt.xticks(x_linea, etiquetas, rotation=30, ha="right")
    plt.title("Tendencia de gasto y predicción del próximo mes")
    plt.xlabel("Mes")
    plt.ylabel("Monto ($)")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.4)
    figura.tight_layout()
    return figura
