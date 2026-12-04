from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt

import datos


def predecir_proximo_mes(gastos):
    totales = datos.total_por_mes(gastos)
    meses = datos.meses_ordenados(totales)

    if len(meses) < 3:
        return {
            "ok": False,
            "mensaje": "La predicción necesita gastos de al menos 3 meses distintos. Ahora hay " + str(len(meses)) + ". Podés cargar datos de ejemplo o agregar gastos de más meses.",
        }

    valores_x = []
    valores_y = []
    numero = 0
    for mes in meses:
        valores_x.append([numero])
        valores_y.append(totales[mes])
        numero = numero + 1

    modelo = LinearRegression()
    modelo.fit(valores_x, valores_y)

    proximo = modelo.predict([[numero]])
    prediccion = proximo[0]

    if prediccion < 0:
        prediccion = 0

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
