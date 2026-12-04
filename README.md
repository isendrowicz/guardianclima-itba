# Control de gastos personales

Aplicación web hecha en Python con Streamlit, para el Challenge de Tecnología (ITBA). Permite registrar gastos, ver resúmenes y gráficos, y estimar el gasto del mes siguiente.

## En qué consiste

- **Programación:** interfaz en el navegador con formularios (`app.py`).
- **Análisis de datos:** los gastos se guardan en un archivo CSV local (`gastos.csv`). Se calculan total, promedio y totales por categoría y por mes, y se muestran gráficos de matplotlib (`datos.py`).
- **Inteligencia Artificial:** una regresión lineal (scikit-learn) predice el gasto del próximo mes a partir de los totales mensuales (`ia.py`). Necesita al menos 3 meses de datos.
- **Ciberseguridad:** registro e inicio de sesión con contraseñas guardadas como hash (SHA-256), validación de lo que se ingresa, máximo de 3 intentos fallidos y cada usuario ve solo sus propios gastos (`seguridad.py`).
- **Cloud y conectividad:** el código se versiona en este repositorio de GitHub.

## Cómo ejecutarlo

Requiere Python 3.10 o superior.

```
python -m venv .venv
.venv\Scripts\activate        (en Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python -m streamlit run app.py
```

Se abre en el navegador en `http://localhost:8501`.

## Cómo probarlo

1. Registrarse con un usuario y una contraseña, e iniciar sesión.
2. En el menú lateral, elegir **Datos de ejemplo** para cargar gastos de prueba (quedan marcados como datos de ejemplo).
3. Recorrer **Resumen**, **Gráficos** y **Predicción IA**.
4. También se puede cargar un gasto propio en **Agregar gasto**.

Los archivos `usuarios.csv` y `gastos.csv` se crean al usar la aplicación y no se suben al repositorio.
