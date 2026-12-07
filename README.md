# GuardianClima ITBA

Aplicación de consola hecha en Python para el Challenge Tecnológico "GuardianClima ITBA".
Permite registrarse e iniciar sesión, consultar el clima actual de una ciudad, guardar un historial global de consultas en un CSV, ver estadísticas y pedirle a una IA un consejo de cómo vestirse.

- **Grupo:** ver `datos_grupo.py` (o la opción 5 "Acerca de..." dentro de la app)
- **Repositorio:** https://github.com/isendrowicz/guardianclima-itba
- **Lenguaje:** Python 3 (probado con Python 3.13; se recomienda Python 3.11 o superior)
- **Interfaz:** consola

## 1. Archivos del proyecto

| Archivo | Para qué sirve |
|---|---|
| `main.py` | Programa principal: los menús (Acceso y Principal). **Este es el que se ejecuta.** |
| `usuarios.py` | Registro, login y validación de contraseñas (`usuarios_simulados.csv`). |
| `clima.py` | Consulta del clima a OpenWeatherMap con `requests`. |
| `historial.py` | Guarda y lee `historial_global.csv` y calcula las estadísticas. |
| `ia.py` | Consejo de vestimenta con la IA Gemini de Google (SDK `google-genai`). |
| `claves.py` | Lee las API keys desde el archivo `.env`. |
| `datos_grupo.py` | Nombre del grupo e integrantes (se muestran en "Acerca de..."). |
| `requirements.txt` | Librerías necesarias. |
| `.env.example` | Modelo del archivo `.env` (con valores de ejemplo, sin claves reales). |
| `.gitignore` | Evita subir `.env`, `__pycache__` y `venv`. |

Los archivos `usuarios_simulados.csv` e `historial_global.csv` **se crean solos** la primera vez que se ejecuta el programa si no existen.

## 2. Configurar el entorno

Necesitás tener instalado Python 3 (https://www.python.org/downloads/). Abrí una terminal dentro de la carpeta del proyecto y ejecutá:

**Windows (PowerShell o CMD)**

```
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
```

**Mac / Linux**

```
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

(Crear el entorno virtual `venv` es opcional pero recomendable. Si no querés usarlo, alcanza con `python -m pip install -r requirements.txt`).

Las librerías que se instalan son:

- `requests`: para hacer las peticiones HTTP a OpenWeatherMap.
- `python-dotenv`: para leer las API keys del archivo `.env`.
- `google-genai`: SDK actual de Google para usar Gemini (**no** el viejo `google-generativeai`).

## 3. Configurar las API keys

La app necesita **dos claves gratuitas**. Las claves **nunca** se escriben en el código: se guardan en un archivo local llamado `.env` que no se sube al repositorio.

### 3.1 Crear el archivo `.env`

1. Copiá el archivo `.env.example` y llamá a la copia `.env` (en la misma carpeta que `main.py`).
   - Windows: `copy .env.example .env`
   - Mac / Linux: `cp .env.example .env`
2. Abrí `.env` con un editor de texto y reemplazá `tu_api_key_aqui` por tus claves reales:

```
OPENWEATHER_API_KEY=tu_clave_de_openweathermap
GEMINI_API_KEY=tu_clave_de_google_ai_studio
```

(Sin comillas y sin espacios alrededor del `=`).

### 3.2 Conseguir la key de OpenWeatherMap (clima)

1. Registrate gratis en https://openweathermap.org/ y confirmá tu email.
2. Entrá a tu perfil → **API keys** y copiá la clave (o creá una nueva).
3. Pegala en `OPENWEATHER_API_KEY` dentro del `.env`.

> **Ojo:** una key recién creada puede tardar **hasta ~2 horas en activarse**. Si al principio la app dice "API Key inválida o aún no activada" (error 401), esperá y reintentá antes de pensar que el código está mal.

### 3.3 Conseguir la key de Gemini (IA)

1. Entrá a https://aistudio.google.com/ con una cuenta de Google.
2. Elegí **Get API key** → **Create API key**.
3. Pegala en `GEMINI_API_KEY` dentro del `.env`.

> Nunca compartas tus claves con nadie ni las subas a internet. Cada persona que quiera ejecutar el proyecto tiene que usar las suyas.

## 4. Ejecutar la aplicación

Desde la carpeta del proyecto:

```
python main.py
```

(En Mac / Linux puede ser `python3 main.py`).

## 5. Flujo de menús

### Menú de Acceso (antes de iniciar sesión)

1. **Iniciar sesión**: pide usuario y contraseña y los compara con `usuarios_simulados.csv`. Si fallan, permite **reintentar** o **volver** al Menú de Acceso.
2. **Registrar nuevo usuario**:
   - Pide un nombre de usuario. Si ya existe, avisa y pide otro.
   - Pide una contraseña y la valida con una función propia (`validar_contrasena` en `usuarios.py`). Se exigen **5 criterios**: al menos 8 caracteres, una mayúscula, una minúscula, un número y un carácter especial.
   - Si no cumple, informa **exactamente qué reglas falló** y sugiere cómo mejorarla, con el formato: *"Tu contraseña no cumple con [reglas]. Para una más segura, considera usar [recomendaciones]."*
   - Si es válida, la guarda y entra **directo** al Menú Principal (auto-login).
3. **Salir de la aplicación**.

### Menú Principal (después de iniciar sesión)

1. **Consultar clima actual y guardar en historial global**: pide una ciudad, muestra temperatura, sensación térmica, condición, humedad y viento (en km/h) y agrega una fila a `historial_global.csv`.
2. **Ver mi historial personal de consultas por ciudad**: pide una ciudad y muestra, ordenadas por fecha, las consultas del usuario logueado en esa ciudad.
3. **Estadísticas globales de uso**: sobre todos los usuarios, muestra la ciudad más consultada, el número total de consultas y la temperatura promedio.
4. **Consejo IA - ¿Cómo me visto hoy?**: usa la última consulta de clima de la sesión (si todavía no hay ninguna, permite elegir una del historial o hacer una consulta nueva) y le pide a la IA un consejo breve de vestimenta.
5. **Acerca de...**: descripción de la app, cómo funciona por dentro (incluida la advertencia sobre guardar contraseñas en texto plano y la mención del hashing), nombre del grupo e integrantes.
6. **Cerrar sesión**: vuelve al Menú de Acceso.

## 6. Archivos CSV

- `usuarios_simulados.csv`: columnas `username,password_simulada`.
- `historial_global.csv`: columnas `NombreDeUsuario, Ciudad, FechaHora, Temperatura_C, Condicion_Clima, Humedad_Porcentaje, Viento_kmh`.
  - `FechaHora` tiene el formato `AAAA-MM-DD HH:MM:SS`.
  - `Condicion_Clima` es la descripción textual que devuelve la API (por ejemplo "cielo claro", "nubes").
  - Este CSV es la fuente de datos para los gráficos de Excel (barras, líneas y torta).

> **Advertencia de seguridad:** guardar las contraseñas en texto plano en `usuarios_simulados.csv` es **inseguro**. Se hace solo como simulación educativa, como pide la consigna. En una aplicación real se guardaría un *hash* de la contraseña (por ejemplo con bcrypt o Argon2) y nunca la contraseña original.

## 7. API de IA utilizada

- **Proveedor:** Google Gemini, con el SDK oficial `google-genai`.
- **Modelo:** `gemini-3.8-flash`, un modelo "flash" con capa gratuita según la documentación oficial de Google (https://ai.google.dev/gemini-api/docs/pricing). Si ese modelo falla, la app prueba automáticamente con `gemini-3.5-flash-lite`, que también tiene capa gratuita. Los nombres de modelos cambian seguido: si en el futuro dan error 404, hay que actualizar la lista `MODELOS` al principio de `ia.py` con el nombre vigente de la documentación.
- **Configuración:** `GEMINI_API_KEY` en el `.env` (ver sección 3.3).
- **Si la IA falla** (cuota agotada, modelo no disponible, sin conexión, key inválida), la app muestra "No se pudo generar el consejo con IA en este momento" y sigue funcionando. Si ves un error de cuota (429), esperá a que se renueve o probá con la cuenta de otra persona: crear otra key de la misma cuenta no reinicia la cuota.

## 8. Manejo de errores

La app está pensada para **no cerrarse con errores**: maneja opciones inválidas, campos vacíos, usuario repetido, contraseña débil, ciudad no encontrada (404), key inválida o sin activar (401), límite de consultas (429), falta de conexión, tiempo de espera agotado, respuestas incompletas de la API, archivos CSV inexistentes, vacíos o con filas dañadas, archivo abierto en Excel (no se puede escribir) y claves faltantes en el `.env` (explica cómo configurarlas). También se cierra de forma ordenada con Ctrl+C.

## 9. Funciones extra (más allá de lo obligatorio)

- Si el primer modelo de IA falla, se prueba automáticamente con uno de respaldo.
- La búsqueda de ciudades del historial ignora mayúsculas y tildes (`cordoba` encuentra `Córdoba`) y, si no hay resultados, muestra las ciudades que el usuario sí consultó.
- El nombre de usuario no distingue mayúsculas de minúsculas (`Ana` y `ana` son el mismo usuario).
- En la opción 4, si no hay una consulta en la sesión, se puede elegir una de las últimas 10 del historial o hacer una consulta nueva sin salir de la opción.
- Mensajes de ayuda cuando falta o no está activada una API key.
- En la opción 1 se muestra el país junto a la ciudad, para distinguir ciudades con el mismo nombre.
