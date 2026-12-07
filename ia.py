try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None
    types = None

MODELOS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]

MENSAJE_ERROR = "No se pudo generar el consejo con IA en este momento."

def armar_prompt(datos):
    prompt = "Sos un asistente que da consejos de vestimenta. "
    prompt = prompt + "Con estos datos del clima actual, decime cómo vestirme hoy. "
    prompt = prompt + f"Ciudad: {datos['ciudad']}. "
    prompt = prompt + f"Temperatura: {datos['temperatura']} °C. "
    if datos["sensacion"] is not None:
        prompt = prompt + f"Sensación térmica: {datos['sensacion']} °C. "
    prompt = prompt + f"Condición: {datos['condicion']}. "
    prompt = prompt + f"Viento: {datos['viento_kmh']} km/h. "
    prompt = prompt + f"Humedad: {datos['humedad']}%. "
    prompt = prompt + "Respondé en español, en un máximo de 4 oraciones, con un tono amable. "
    prompt = prompt + "Sé práctico: nombrá prendas concretas y avisá si conviene llevar "
    prompt = prompt + "paraguas, campera o protector solar. No uses viñetas ni formato especial."
    return prompt

def obtener_consejo(api_key, datos):
    if genai is None:
        print(MENSAJE_ERROR)
        print("Detalle: falta instalar google-genai. Usá: pip install -r requirements.txt")
        return MENSAJE_ERROR

    prompt = armar_prompt(datos)
    ultimo_error = ""

    for modelo in MODELOS:
        try:
            cliente = genai.Client(
                api_key=api_key,
                http_options=types.HttpOptions(timeout=30000),
            )
            respuesta = cliente.models.generate_content(
                model=modelo,
                contents=prompt,
            )
            texto = respuesta.text
            if texto is not None and texto.strip() != "":
                return texto.strip()
            ultimo_error = "la IA devolvió una respuesta vacía"
        except Exception as error:
            ultimo_error = str(error)

    print(f"{MENSAJE_ERROR} Detalle: {ultimo_error}")
    if "429" in ultimo_error or "RESOURCE_EXHAUSTED" in ultimo_error:
        print("Parece que se agotó la cuota gratuita. Esperá un rato o probá con otra cuenta.")
    elif "401" in ultimo_error or "403" in ultimo_error or "API key" in ultimo_error:
        print("Revisá que GEMINI_API_KEY en el archivo .env sea correcta.")
    return MENSAJE_ERROR
