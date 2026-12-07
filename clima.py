# clima.py
# Consulta el clima actual en OpenWeatherMap usando la librería requests.

# Si requests no está instalado, avisamos en vez de romper la app
try:
    import requests
except ImportError:
    requests = None

URL_CLIMA = "https://api.openweathermap.org/data/2.5/weather"


def obtener_clima(ciudad, api_key):
    # Pide el clima de una ciudad. Devuelve un diccionario con los datos
    # ya listos para usar, o None si algo salió mal (el error se muestra acá).
    if requests is None:
        print("Falta instalar la librería requests. Usá: pip install -r requirements.txt")
        return None

    # Parámetros de la consulta (q=ciudad, appid=clave, units=metric -> Celsius)
    parametros = {
        "q": ciudad,
        "appid": api_key,
        "units": "metric",
        "lang": "es",
    }

    try:
        respuesta = requests.get(URL_CLIMA, params=parametros, timeout=10)
    except requests.exceptions.Timeout:
        print("Error: el servidor del clima tardó demasiado en responder. Probá de nuevo.")
        return None
    except requests.exceptions.ConnectionError:
        print("Error de conexión: revisá tu internet e intentá de nuevo.")
        return None
    except requests.exceptions.RequestException as error:
        print(f"Error en la petición al servicio del clima: {error}")
        return None

    # Revisamos el código de respuesta del servidor
    codigo = respuesta.status_code
    if codigo == 401:
        print("Error de autenticación OWM: API Key inválida o aún no activada.")
        print("(Una key nueva puede tardar hasta 2 horas en activarse).")
        return None
    if codigo == 404:
        print(f"Error OWM: Ciudad '{ciudad}' no encontrada. Revisá cómo la escribiste.")
        return None
    if codigo == 429:
        print("Error OWM: se superó el límite de consultas. Esperá un rato y probá de nuevo.")
        return None
    if codigo != 200:
        print(f"Error HTTP OWM: el servidor respondió con el código {codigo}.")
        return None

    # Pasamos la respuesta a diccionario
    try:
        datos_api = respuesta.json()
    except ValueError:
        print("Error: la respuesta del servicio del clima no se pudo leer.")
        return None

    return extraer_datos(datos_api, ciudad)


def extraer_datos(datos_api, ciudad_pedida):
    # Saca del JSON de OpenWeatherMap solo los datos que usamos.
    # Si falta alguno, avisa y devuelve None.
    try:
        temperatura = round(float(datos_api["main"]["temp"]), 1)
        sensacion = round(float(datos_api["main"]["feels_like"]), 1)
        humedad = int(datos_api["main"]["humidity"])
        condicion = datos_api["weather"][0]["description"]
        # El viento viene en metros por segundo: lo pasamos a km/h (x 3.6)
        viento_ms = float(datos_api["wind"]["speed"])
        viento_kmh = round(viento_ms * 3.6, 1)
    except (KeyError, IndexError, TypeError, ValueError):
        print("Error: la respuesta del clima vino incompleta. Probá de nuevo más tarde.")
        return None

    # Nombre de la ciudad: usamos el que devuelve la API (queda más parejo)
    nombre = ciudad_pedida
    pais = ""
    if "name" in datos_api and datos_api["name"] != "":
        nombre = datos_api["name"]
    if "sys" in datos_api and "country" in datos_api["sys"]:
        pais = datos_api["sys"]["country"]

    datos = {
        "ciudad": nombre,
        "pais": pais,
        "temperatura": temperatura,
        "sensacion": sensacion,
        "condicion": condicion,
        "humedad": humedad,
        "viento_kmh": viento_kmh,
    }
    return datos
