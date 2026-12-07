# main.py
# GuardianClima ITBA - aplicación de consola.
# Acá están los menús. La lógica está en los otros archivos:
#   usuarios.py   -> registro, login y validación de contraseñas
#   clima.py      -> consulta a OpenWeatherMap
#   historial.py  -> historial_global.csv y estadísticas
#   ia.py         -> consejo de vestimenta con IA (Gemini)
#   claves.py     -> lectura de las API keys del archivo .env
#   datos_grupo.py-> nombre del grupo e integrantes

import claves
import clima
import datos_grupo
import historial
import ia
import usuarios


def linea():
    # Imprime una línea para separar partes de la pantalla
    print("=" * 50)


def pedir_texto(mensaje):
    # Pide un texto por teclado y le saca los espacios de los costados
    return input(mensaje).strip()


def pedir_opcion(mensaje, opciones_validas):
    # Pide una opción hasta que la persona escriba una válida
    while True:
        eleccion = pedir_texto(mensaje)
        if eleccion in opciones_validas:
            return eleccion
        print("Opción no válida. Elegí una de las opciones del menú.")


# ---------------------------------------------------------------
# MENÚ DE ACCESO
# ---------------------------------------------------------------

def iniciar_sesion():
    # Pide usuario y contraseña. Devuelve el nombre de usuario si el login
    # sale bien, o None si la persona decide volver al Menú de Acceso.
    print("\n--- Iniciar sesión ---")
    while True:
        nombre = pedir_texto("Nombre de usuario: ")
        contrasena = input("Contraseña: ")

        usuario = usuarios.verificar_credenciales(nombre, contrasena)
        if usuario is not None:
            print(f"\n¡Bienvenido/a, {usuario}!")
            return usuario

        print("\nUsuario o contraseña incorrectos.")
        print("1. Reintentar")
        print("2. Volver al Menú de Acceso")
        eleccion = pedir_opcion("Elegí una opción: ", ["1", "2"])
        if eleccion == "2":
            return None


def registrar_usuario():
    # Registra un usuario nuevo. Devuelve el nombre si se registró bien
    # (así entra directo al Menú Principal) o None si se cancela.
    print("\n--- Registrar nuevo usuario ---")
    print("(Si querés volver al menú, dejá el campo vacío y apretá Enter)")

    # Primero pedimos el nombre de usuario, hasta que sea válido y no exista
    while True:
        nombre = pedir_texto("Nuevo nombre de usuario: ")
        if nombre == "":
            return None
        if nombre.lower() == "username":
            print("Ese nombre no está permitido. Elegí otro.")
        elif usuarios.usuario_existe(nombre):
            print(f"El usuario '{nombre}' ya existe. Elegí otro nombre.")
        else:
            break

    # Después pedimos la contraseña, hasta que cumpla las reglas
    print("\nLa contraseña debe tener: 8 caracteres o más, una mayúscula,")
    print("una minúscula, un número y un carácter especial (por ejemplo ! @ # $ %).")
    while True:
        contrasena = input("Contraseña: ")
        if contrasena == "":
            return None
        reglas, recomendaciones = usuarios.validar_contrasena(contrasena)
        if len(reglas) == 0:
            break
        print()
        print(usuarios.armar_mensaje_contrasena(reglas, recomendaciones))
        print("Probá con otra contraseña.\n")

    if usuarios.guardar_usuario(nombre, contrasena):
        print(f"\n¡Usuario '{nombre}' registrado con éxito! Entrando al programa...")
        return nombre
    print("No se pudo completar el registro. Intentá de nuevo más tarde.")
    return None


def menu_acceso():
    # Muestra el menú de acceso. Devuelve el usuario logueado,
    # o None si la persona elige salir de la aplicación.
    while True:
        linea()
        print("   GUARDIANCLIMA ITBA - Menú de Acceso")
        linea()
        print("1. Iniciar sesión")
        print("2. Registrar nuevo usuario")
        print("3. Salir de la aplicación")
        eleccion = pedir_opcion("Elegí una opción: ", ["1", "2", "3"])

        if eleccion == "1":
            usuario = iniciar_sesion()
            if usuario is not None:
                return usuario
        elif eleccion == "2":
            usuario = registrar_usuario()
            if usuario is not None:
                return usuario
        else:
            return None


# ---------------------------------------------------------------
# MENÚ PRINCIPAL
# ---------------------------------------------------------------

def mostrar_clima(datos):
    # Muestra los datos del clima de forma clara
    ciudad = datos["ciudad"]
    if datos["pais"] != "":
        ciudad = ciudad + ", " + datos["pais"]
    print(f"\n--- Clima actual en {ciudad} ---")
    print(f"Temperatura:        {datos['temperatura']} °C")
    print(f"Sensación térmica:  {datos['sensacion']} °C")
    print(f"Condición:          {datos['condicion']}")
    print(f"Humedad:            {datos['humedad']} %")
    print(f"Viento:             {datos['viento_kmh']} km/h")


def consultar_clima(usuario):
    # Opción 1: pide una ciudad, consulta la API y guarda la consulta.
    # Devuelve los datos del clima (o None si no se pudo consultar).
    print("\n--- Consultar clima actual ---")
    ciudad = pedir_texto("Nombre de la ciudad: ")
    if ciudad == "":
        print("No escribiste ninguna ciudad.")
        return None

    api_key = claves.leer_clave("OPENWEATHER_API_KEY")
    if api_key is None:
        return None

    datos = clima.obtener_clima(ciudad, api_key)
    if datos is None:
        return None

    mostrar_clima(datos)
    if historial.guardar_consulta(usuario, datos):
        print("\nLa consulta se guardó en historial_global.csv.")
    return datos


def ver_historial_personal(usuario):
    # Opción 2: muestra las consultas del usuario para una ciudad
    print("\n--- Mi historial por ciudad ---")
    ciudad = pedir_texto("Ciudad a buscar: ")
    if ciudad == "":
        print("No escribiste ninguna ciudad.")
        return

    filas = historial.consultas_de_usuario_en_ciudad(usuario, ciudad)
    if len(filas) == 0:
        print(f"No tenés consultas guardadas para '{ciudad}'.")
        mis_ciudades = historial.ciudades_de_usuario(usuario)
        if len(mis_ciudades) > 0:
            print("Ciudades que consultaste: " + ", ".join(mis_ciudades))
        return

    print(f"\nConsultas de {usuario} en {filas[0][1]} ({len(filas)} en total):")
    print(f"{'Fecha':<12}{'Hora':<10}{'Temp (°C)':<11}{'Condición':<25}{'Hum (%)':<9}{'Viento (km/h)'}")
    print("-" * 80)
    for fila in filas:
        # La fecha y la hora vienen juntas ("2026-12-06 15:30:45"): las separamos
        partes = fila[2].split(" ")
        fecha = partes[0]
        hora = ""
        if len(partes) > 1:
            hora = partes[1]
        print(f"{fecha:<12}{hora:<10}{fila[3]:<11}{fila[4]:<25}{fila[5]:<9}{fila[6]}")


def ver_estadisticas():
    # Opción 3: estadísticas de todos los usuarios
    print("\n--- Estadísticas globales de uso ---")
    resultado = historial.calcular_estadisticas()
    if resultado is None:
        print("Todavía no hay consultas guardadas. Usá la opción 1 para hacer una.")
        return

    print(f"Ciudad más consultada:     {resultado['ciudad_top']} ({resultado['consultas_ciudad_top']} consultas)")
    print(f"Número total de consultas: {resultado['total']}")
    if resultado["promedio_temp"] is None:
        print("Temperatura promedio:      no se pudo calcular")
    else:
        promedio = round(resultado["promedio_temp"], 1)
        print(f"Temperatura promedio:      {promedio} °C")

    print("\nEl archivo historial_global.csv está actualizado y listo para armar")
    print("los gráficos en Excel. Está en esta carpeta:")
    print(historial.ARCHIVO_HISTORIAL)


def fila_a_datos(fila):
    # Convierte una fila del historial en un diccionario como el del clima.
    # En el CSV no se guarda la sensación térmica, por eso queda en None.
    datos = {
        "ciudad": fila[1],
        "pais": "",
        "temperatura": fila[3],
        "sensacion": None,
        "condicion": fila[4],
        "humedad": fila[5],
        "viento_kmh": fila[6],
    }
    return datos


def elegir_consulta_del_historial(usuario):
    # Deja elegir una de las últimas consultas del usuario.
    # Devuelve los datos elegidos o None.
    filas = historial.ultimas_consultas_de_usuario(usuario, 10)
    if len(filas) == 0:
        print("Todavía no tenés consultas guardadas en tu historial.")
        return None
    print("\nTus últimas consultas:")
    numero = 1
    for fila in filas:
        print(f"{numero}. {fila[1]} - {fila[2]} - {fila[3]} °C - {fila[4]}")
        numero = numero + 1
    opciones = []
    for i in range(1, len(filas) + 1):
        opciones.append(str(i))
    eleccion = pedir_opcion("Elegí el número de la consulta: ", opciones)
    return fila_a_datos(filas[int(eleccion) - 1])


def consejo_ia(usuario, ultima_consulta):
    # Opción 4: consejo de vestimenta con IA.
    # Devuelve la última consulta (por si se hizo una nueva).
    print("\n--- Consejo IA: ¿Cómo me visto hoy? ---")
    datos = ultima_consulta

    if datos is None:
        print("Todavía no hiciste ninguna consulta de clima en esta sesión.")
        print("1. Elegir una consulta de mi historial")
        print("2. Hacer una consulta nueva")
        print("3. Volver al menú principal")
        eleccion = pedir_opcion("Elegí una opción: ", ["1", "2", "3"])
        if eleccion == "1":
            datos = elegir_consulta_del_historial(usuario)
        elif eleccion == "2":
            datos = consultar_clima(usuario)
            ultima_consulta = datos
        if datos is None:
            return ultima_consulta
    else:
        print(f"Se usará tu última consulta: {datos['ciudad']}, {datos['temperatura']} °C, {datos['condicion']}.")

    api_key = claves.leer_clave("GEMINI_API_KEY")
    if api_key is None:
        return ultima_consulta

    print("\nPidiendo el consejo a la IA, un momento...")
    consejo = ia.obtener_consejo(api_key, datos)
    print("\n--- Consejo de vestimenta ---")
    print(consejo)
    return ultima_consulta


def acerca_de():
    # Opción 5: información sobre la aplicación
    linea()
    print("   ACERCA DE GUARDIANCLIMA ITBA")
    linea()
    print(f"Grupo: {datos_grupo.NOMBRE_GRUPO}")
    print("Desarrolladores:")
    for integrante in datos_grupo.INTEGRANTES:
        print(f"  - {integrante}")

    print("\nQUÉ ES")
    print("GuardianClima ITBA es una aplicación de consola en Python. Permite")
    print("registrarse, consultar el clima actual de una ciudad, guardar un")
    print("historial global de consultas, ver estadísticas y pedir a una IA un")
    print("consejo de cómo vestirse.")

    print("\nCÓMO SE USA")
    print("Menú de Acceso:")
    print("  1. Iniciar sesión: pide usuario y contraseña. Si fallan, se puede")
    print("     reintentar o volver al menú.")
    print("  2. Registrar nuevo usuario: pide un nombre (no puede repetirse) y una")
    print("     contraseña segura. Si el registro sale bien, se entra directo.")
    print("  3. Salir de la aplicación.")
    print("Menú Principal:")
    print("  1. Consultar clima actual: pide una ciudad, muestra el clima y lo")
    print("     guarda en el historial.")
    print("  2. Ver mi historial personal: muestra mis consultas de una ciudad.")
    print("  3. Estadísticas globales: ciudad más consultada, total de consultas")
    print("     y temperatura promedio de todos los usuarios.")
    print("  4. Consejo IA: sugiere cómo vestirse según el clima.")
    print("  5. Acerca de...: esta pantalla.")
    print("  6. Cerrar sesión: vuelve al Menú de Acceso.")

    print("\nCÓMO FUNCIONA POR DENTRO")
    print("- Usuarios: se guardan en usuarios_simulados.csv (username,")
    print("  password_simulada). Al registrarse, una función propia revisa que la")
    print("  contraseña tenga 8 caracteres o más, mayúscula, minúscula, número y")
    print("  carácter especial. Si falla alguna regla, avisa cuál y sugiere cómo")
    print("  mejorarla.")
    print("- ADVERTENCIA: guardar contraseñas en texto plano es INSEGURO. Se hace")
    print("  acá solo como simulación educativa. En una aplicación real se usa")
    print("  HASHING: la contraseña se transforma con una función de una sola")
    print("  vía (por ejemplo bcrypt o Argon2, mejor si lleva una 'sal') y solo")
    print("  se guarda el hash, nunca la contraseña original.")
    print("- Clima: se consulta la API de OpenWeatherMap (con la librería requests)")
    print("  y cada consulta se agrega como una fila a historial_global.csv con")
    print("  usuario, ciudad, fecha y hora, temperatura, condición, humedad y")
    print("  viento en km/h.")
    print("- Estadísticas: se leen todas las filas de historial_global.csv y se")
    print("  calculan la ciudad más consultada, el total y el promedio. Ese mismo")
    print("  CSV sirve para armar los gráficos en Excel.")
    print("- IA: se envían los datos del clima (temperatura, sensación, condición,")
    print("  viento y humedad) a la IA Gemini de Google, que devuelve un consejo")
    print("  corto. Si la IA falla, la app avisa y sigue funcionando.")
    print("- Las API keys se leen del archivo .env y no están en el código.")


def menu_principal(usuario):
    # Menú que se ve después de iniciar sesión.
    # "ultima_consulta" guarda el último clima consultado en esta sesión.
    ultima_consulta = None
    while True:
        print()
        linea()
        print(f"   MENÚ PRINCIPAL - Usuario: {usuario}")
        linea()
        print("1. Consultar clima actual y guardar en historial global")
        print("2. Ver mi historial personal de consultas por ciudad")
        print("3. Estadísticas globales de uso")
        print("4. Consejo IA - ¿Cómo me visto hoy?")
        print("5. Acerca de...")
        print("6. Cerrar sesión")
        eleccion = pedir_opcion("Elegí una opción: ", ["1", "2", "3", "4", "5", "6"])

        # Si algo falla de forma inesperada, mostramos el error y seguimos
        try:
            if eleccion == "1":
                datos = consultar_clima(usuario)
                if datos is not None:
                    ultima_consulta = datos
            elif eleccion == "2":
                ver_historial_personal(usuario)
            elif eleccion == "3":
                ver_estadisticas()
            elif eleccion == "4":
                ultima_consulta = consejo_ia(usuario, ultima_consulta)
            elif eleccion == "5":
                acerca_de()
            else:
                print("\nSesión cerrada. ¡Hasta pronto!")
                return
        except (KeyboardInterrupt, EOFError):
            # Ctrl+C o fin de entrada: lo dejamos pasar para salir del programa
            raise
        except Exception as error:
            print(f"\nOcurrió un error inesperado: {error}")
            print("Volvemos al menú.")


def main():
    # Programa principal: carga las claves y repite Acceso -> Menú Principal
    claves.cargar_env()
    usuarios.asegurar_archivo_usuarios()
    historial.asegurar_archivo_historial()

    while True:
        usuario = menu_acceso()
        if usuario is None:
            print("\n¡Gracias por usar GuardianClima ITBA! Hasta la próxima.")
            return
        menu_principal(usuario)


# Esto hace que main() se ejecute solo cuando corremos "python main.py"
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\nPrograma cerrado. ¡Hasta la próxima!")
