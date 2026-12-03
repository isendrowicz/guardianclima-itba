# app.py
# Este es el archivo de la interfaz. Muestra pantallas, botones y formularios
# usando Streamlit, y llama a las funciones de los otros archivos.

import datetime
import os

import streamlit as st
import matplotlib.pyplot as plt

import seguridad
import datos
import ia

# Esta línea tiene que ir primero, antes de otros comandos de Streamlit.
# Arma el título de la pestaña del navegador y un diseño centrado.
st.set_page_config(
    page_title="Control de gastos personales",
    page_icon="💰",
    layout="centered",
)


def iniciar_estado():
    # session_state es una memoria que se conserva entre una interacción
    # y la siguiente. Streamlit vuelve a ejecutar todo el archivo cada vez
    # que se toca un botón, así que sin esto se olvidaría quién inició sesión.
    if "usuario" not in st.session_state:
        st.session_state.usuario = None
    if "intentos" not in st.session_state:
        st.session_state.intentos = 0
    if "login_bloqueado" not in st.session_state:
        st.session_state.login_bloqueado = False
    if "resultado_ia" not in st.session_state:
        st.session_state.resultado_ia = None


def mostrar_login():
    # Formulario de inicio de sesión. Si hay 3 intentos fallidos,
    # se bloquea el ingreso en esta sesión.
    if st.session_state.login_bloqueado:
        st.error(
            "Se alcanzó el máximo de 3 intentos. Por seguridad, "
            "el inicio de sesión quedó bloqueado en esta sesión. "
            "Cerrá la pestaña y volvé a abrirla para intentar de nuevo."
        )
        return

    st.subheader("Iniciar sesión")
    with st.form("formulario_login"):
        nombre = st.text_input("Usuario", key="login_usuario")
        contrasena = st.text_input(
            "Contraseña",
            type="password",
            key="login_contrasena",
        )
        enviar = st.form_submit_button("Ingresar")

    if enviar:
        if seguridad.verificar_usuario(nombre, contrasena):
            st.session_state.usuario = nombre.strip()
            st.session_state.intentos = 0
            st.session_state.resultado_ia = None
            st.rerun()
        else:
            st.session_state.intentos = st.session_state.intentos + 1
            restantes = seguridad.maximo_intentos - st.session_state.intentos
            if restantes > 0:
                st.error(
                    "Usuario o contraseña incorrectos. Te quedan "
                    + str(restantes)
                    + " intento(s)."
                )
            else:
                st.session_state.login_bloqueado = True
                st.rerun()


def mostrar_registro():
    # Formulario para crear un usuario nuevo.
    st.subheader("Crear un usuario nuevo")
    with st.form("formulario_registro"):
        nombre = st.text_input(
            "Nombre de usuario (mínimo 3 caracteres, sin espacios)",
            key="registro_usuario",
        )
        contrasena = st.text_input(
            "Contraseña (mínimo 6 caracteres)",
            type="password",
            key="registro_contrasena",
        )
        enviar = st.form_submit_button("Registrarme")

    if enviar:
        error = seguridad.registrar_usuario(nombre, contrasena)
        if error is not None:
            st.error(error)
        else:
            st.success(
                "Usuario registrado con éxito. Ahora iniciá sesión "
                "en la pestaña Iniciar sesión."
            )


def pantalla_acceso():
    # Primera pantalla: todavía no hay nadie logueado.
    st.title("Control de gastos personales")
    st.write(
        "Registrá tus gastos, mirá resúmenes y gráficos, "
        "y estimá el gasto del mes siguiente."
    )
    pestaña_login, pestaña_registro = st.tabs(
        ["Iniciar sesión", "Registrarse"]
    )
    with pestaña_login:
        mostrar_login()
    with pestaña_registro:
        mostrar_registro()


def pagina_agregar(usuario):
    # Formulario para cargar un gasto nuevo.
    st.header("Agregar un gasto")
    with st.form("formulario_gasto"):
        fecha = st.date_input(
            "Fecha",
            value=datetime.date.today(),
            key="gasto_fecha",
        )
        categoria = st.selectbox(
            "Categoría",
            datos.categorias,
            key="gasto_categoria",
        )
        texto_monto = st.text_input(
            "Monto (por ejemplo 1500.50 o 1500,50)",
            key="gasto_monto",
        )
        descripcion = st.text_input(
            "Descripción (opcional)",
            key="gasto_descripcion",
        )
        enviar = st.form_submit_button("Guardar gasto")

    if enviar:
        fecha_texto = fecha.strftime("%Y-%m-%d")
        fecha_ok = datos.validar_fecha(fecha_texto)
        monto = datos.validar_monto(texto_monto)
        if fecha_ok is None:
            st.error("La fecha no es válida. No se guardó el gasto.")
        elif monto is None:
            st.error(
                "El monto tiene que ser un número mayor que 0. "
                "No se guardó el gasto."
            )
        else:
            datos.guardar_gasto(
                fecha_ok,
                categoria,
                monto,
                descripcion,
                usuario,
            )
            st.success(
                "Gasto guardado: "
                + fecha_ok
                + " | "
                + categoria
                + " | $ "
                + "{:.2f}".format(monto)
            )


def pagina_gastos(usuario):
    # Lista de los gastos de la persona que inició sesión.
    st.header("Mis gastos")
    gastos = datos.leer_gastos_de_usuario(usuario)
    if len(gastos) == 0:
        st.info("Todavía no tenés gastos cargados.")
        return

    filas = []
    for gasto in gastos:
        fila = {
            "Fecha": gasto["fecha"],
            "Categoría": gasto["categoria"],
            "Monto": gasto["monto"],
            "Descripción": gasto["descripcion"],
        }
        filas.append(fila)
    st.dataframe(filas, width="stretch")
    st.write("Cantidad de gastos: " + str(len(gastos)))


def pagina_resumen(usuario):
    # Muestra total, promedio, categoría más alta, totales por categoría y por mes.
    st.header("Resumen de gastos")
    gastos = datos.leer_gastos_de_usuario(usuario)
    if len(gastos) == 0:
        st.info("Todavía no tenés gastos cargados.")
        return

    total = datos.calcular_total(gastos)
    promedio = datos.calcular_promedio(gastos)
    por_cat = datos.total_por_categoria(gastos)

    mayor_nombre = None
    mayor_valor = -1
    for categoria in datos.categorias:
        if por_cat[categoria] > mayor_valor:
            mayor_valor = por_cat[categoria]
            mayor_nombre = categoria

    columna1, columna2, columna3 = st.columns(3)
    columna1.metric("Total gastado", "$ " + "{:.2f}".format(total))
    columna2.metric("Promedio por gasto", "$ " + "{:.2f}".format(promedio))
    columna3.metric(
        "Mayor categoría",
        mayor_nombre,
        "$ " + "{:.2f}".format(mayor_valor),
    )

    st.subheader("Total por categoría")
    filas_cat = []
    for categoria in datos.categorias:
        if por_cat[categoria] > 0:
            fila = {"Categoría": categoria, "Total": por_cat[categoria]}
            filas_cat.append(fila)
    st.dataframe(filas_cat, width="stretch")

    st.subheader("Total por mes")
    por_mes = datos.total_por_mes(gastos)
    meses = datos.meses_ordenados(por_mes)
    filas_mes = []
    for mes in meses:
        fila = {"Mes": mes, "Total": por_mes[mes]}
        filas_mes.append(fila)
    st.dataframe(filas_mes, width="stretch")


def pagina_graficos(usuario):
    # Muestra los dos gráficos de matplotlib en la página
    # y también los guarda como archivos PNG.
    st.header("Gráficos")
    gastos = datos.leer_gastos_de_usuario(usuario)
    if len(gastos) == 0:
        st.info("Todavía no tenés gastos cargados. No se pueden armar gráficos.")
        return

    st.subheader("Gasto por categoría")
    figura_cat = datos.armar_grafico_categorias(gastos)
    if figura_cat is not None:
        st.pyplot(figura_cat)
        ruta_cat = os.path.join(
            datos.carpeta_del_programa,
            "grafico_por_categoria.png",
        )
        datos.guardar_grafico(figura_cat, ruta_cat)
        plt.close(figura_cat)
        st.caption("También se guardó el archivo grafico_por_categoria.png")

    st.subheader("Gasto por mes")
    figura_mes = datos.armar_grafico_meses(gastos)
    if figura_mes is not None:
        st.pyplot(figura_mes)
        ruta_mes = os.path.join(
            datos.carpeta_del_programa,
            "grafico_por_mes.png",
        )
        datos.guardar_grafico(figura_mes, ruta_mes)
        plt.close(figura_mes)
        st.caption("También se guardó el archivo grafico_por_mes.png")


def pagina_prediccion(usuario):
    # Calcula y muestra la predicción del mes siguiente.
    st.header("Predicción del próximo mes (IA)")
    st.write(
        "Se usa una regresión lineal con los totales de cada mes "
        "para estimar el mes siguiente. Hace falta tener gastos "
        "de al menos 3 meses distintos."
    )
    gastos = datos.leer_gastos_de_usuario(usuario)
    if len(gastos) == 0:
        st.info("Todavía no tenés gastos cargados.")
        return

    if st.button("Calcular predicción", key="boton_prediccion"):
        st.session_state.resultado_ia = ia.predecir_proximo_mes(gastos)

    resultado = st.session_state.resultado_ia
    if resultado is None:
        st.caption("Tocá el botón para calcular la estimación.")
        return

    if not resultado["ok"]:
        st.warning(resultado["mensaje"])
        return

    st.success(
        "Predicción para el próximo mes: $ "
        + "{:.2f}".format(resultado["prediccion"])
    )

    pendiente = resultado["pendiente"]
    if pendiente > 0:
        st.write("Según la tendencia, tus gastos vienen subiendo.")
    elif pendiente < 0:
        st.write("Según la tendencia, tus gastos vienen bajando.")
    else:
        st.write("Según la tendencia, tus gastos vienen estables.")

    st.write(
        "Se usaron los totales de "
        + str(resultado["cantidad_meses"])
        + " meses:"
    )
    filas_mes = []
    for mes in resultado["meses"]:
        fila = {"Mes": mes, "Total": resultado["totales"][mes]}
        filas_mes.append(fila)
    st.dataframe(filas_mes, width="stretch")

    figura = ia.armar_grafico_prediccion(resultado)
    if figura is not None:
        st.pyplot(figura)
        plt.close(figura)

    st.info(
        "Esto es una estimación simple (regresión lineal). "
        "No es una promesa ni un cálculo exacto. Sirve como orientación."
    )


def pagina_ejemplo(usuario):
    # Carga gastos de demostración, claramente marcados.
    st.header("Cargar datos de ejemplo")
    st.write(
        "Se van a agregar gastos de demostración de varios meses, "
        "marcados como **DATO DE EJEMPLO** en la descripción."
    )
    st.write(
        "Son solo para probar el resumen, los gráficos y la predicción. "
        "Si los cargás otra vez, se van a duplicar."
    )
    if st.button("Cargar datos de ejemplo", key="boton_ejemplo"):
        cantidad = datos.cargar_datos_ejemplo(usuario)
        st.session_state.resultado_ia = None
        st.success(
            "Se agregaron "
            + str(cantidad)
            + " gastos de ejemplo para el usuario "
            + usuario
            + "."
        )


def pantalla_principal():
    # Pantalla que se ve después de iniciar sesión: menú a la izquierda
    # y el contenido de la sección elegida a la derecha.
    usuario = st.session_state.usuario
    st.sidebar.title("Menú")
    st.sidebar.write("Usuario: **" + usuario + "**")

    opciones = [
        "Agregar gasto",
        "Mis gastos",
        "Resumen",
        "Gráficos",
        "Predicción IA",
        "Datos de ejemplo",
    ]
    seccion = st.sidebar.radio(
        "Elegí una sección",
        opciones,
        key="menu_seccion",
    )

    st.sidebar.markdown("---")
    if st.sidebar.button("Cerrar sesión", key="boton_cerrar_sesion"):
        st.session_state.usuario = None
        st.session_state.resultado_ia = None
        st.rerun()

    st.title("Control de gastos")
    st.caption("Sesión de " + usuario)

    if seccion == "Agregar gasto":
        pagina_agregar(usuario)
    elif seccion == "Mis gastos":
        pagina_gastos(usuario)
    elif seccion == "Resumen":
        pagina_resumen(usuario)
    elif seccion == "Gráficos":
        pagina_graficos(usuario)
    elif seccion == "Predicción IA":
        pagina_prediccion(usuario)
    elif seccion == "Datos de ejemplo":
        pagina_ejemplo(usuario)


def main():
    iniciar_estado()
    if st.session_state.usuario is None:
        pantalla_acceso()
    else:
        pantalla_principal()


# Streamlit ejecuta este archivo de arriba a abajo en cada interacción.
# Llamamos a main() para arrancar la pantalla que corresponda.
main()
