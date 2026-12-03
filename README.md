# Control de gastos personales

Programa con interfaz gráfica, hecho en Python y Streamlit, para registrar gastos, ver un resumen, armar gráficos y estimar el gasto del mes siguiente.

Fue pensado como proyecto final del Challenge de Tecnología (ITBA). Integra los cinco módulos del curso: Programación, Análisis de Datos, Inteligencia Artificial, Ciberseguridad y Cloud y Conectividad.

## Qué hace

- Se abre en el navegador (no se usa la terminal para cargar los datos).
- Pedís un usuario y una contraseña para registrarte o iniciar sesión. La contraseña se escribe oculta.
- La contraseña no se guarda en texto: se guarda un hash con sal (ver `seguridad.py`).
- Después de 3 intentos fallidos, el inicio de sesión se bloquea en esa sesión.
- Cada persona solo ve sus propios gastos.
- Podés cargar un gasto (fecha, categoría, monto y descripción).
- Los datos se guardan en un archivo CSV local llamado `gastos.csv`.
- El programa calcula total, promedio, categoría con más gasto, total por categoría y total por mes.
- Muestra dos gráficos de matplotlib (barras por categoría y línea por mes) y los guarda también como PNG.
- Con una regresión lineal (scikit-learn) estima el gasto del próximo mes, si hay al menos 3 meses de datos, y dibuja la recta de tendencia.
- Incluye una opción para cargar datos de ejemplo, claramente marcados como `DATO DE EJEMPLO`.

## Cómo instalar y ejecutar (Windows, PowerShell)

Hace falta **Python 3.10 o superior**. El proyecto se probó con Python 3.13.

1. Abrí PowerShell y entrá a la carpeta del proyecto. Si está en el Escritorio:

```powershell
cd $env:USERPROFILE\Desktop\proyecto-gastos
```

2. Creá un entorno virtual (una carpeta propia del proyecto para las librerías):

```powershell
python -m venv .venv
```

Si `python` no funciona, probá `py -m venv .venv`.

3. Activalo:

```powershell
.\.venv\Scripts\Activate.ps1
```

Si PowerShell dice que no puede ejecutar scripts, corré primero esto (solo vale para esta ventana) y después repetí el `Activate.ps1`:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Cuando está activado, suele aparecer `(.venv)` al inicio de la línea.

4. Instalá las librerías:

```powershell
pip install -r requirements.txt
```

Esto instala `streamlit` (la interfaz), `matplotlib` (gráficos) y `scikit-learn` (la herramienta de IA).

5. Ejecutá el programa:

```powershell
streamlit run app.py
```

Se tiene que abrir el navegador en `http://localhost:8501`. Si no se abre solo, copiá esa dirección y pegala en Chrome, Edge o Firefox.

Para cortar el programa, volvé a la ventana de PowerShell y tocá `Ctrl + C`.

### Si no pudiste activar el entorno virtual

Podés ejecutar sin activarlo, usando el Python de la carpeta `.venv`:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### En Mac o Linux

```bash
cd proyecto-gastos
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Si algo falla

- Si no está Python, instalo desde [python.org](https://www.python.org/downloads/) y, en el instalador de Windows, marcá **Add python.exe to PATH**.
- Si faltan librerías, activá el entorno otra vez y repetí `pip install -r requirements.txt`.
- Si el puerto 8501 está ocupado, Streamlit va a ofrecer otro (por ejemplo 8502). Usá la URL que muestre la terminal.
- Los gráficos se ven en la página y también se guardan como `grafico_por_categoria.png` y `grafico_por_mes.png` en esta misma carpeta.

## Estructura del proyecto

| Archivo | Para qué sirve |
| --- | --- |
| `app.py` | Interfaz gráfica (pantallas, formularios y menú) |
| `seguridad.py` | Registro, inicio de sesión y protección de contraseñas |
| `datos.py` | CSV, cálculos y gráficos de matplotlib |
| `ia.py` | Predicción del gasto del próximo mes y su gráfico de tendencia |
| `requirements.txt` | Lista de librerías que hay que instalar |
| `.gitignore` | Indica qué archivos no se suben a GitHub |

Al usar el programa se crean (en esta misma carpeta) `usuarios.csv`, `gastos.csv`, `grafico_por_categoria.png` y `grafico_por_mes.png`. Esos archivos no se suben a GitHub.

## Guion de demo (unos 3 minutos)

Este guion recorre los 5 módulos de la consigna, ahora con la interfaz en el navegador. Conviene tener el programa ya abierto (`streamlit run app.py`).

1. **Presentación (15 s).** “Armamos un control de gastos personales en Python, con una interfaz hecha con Streamlit. Cada integrante puede registrarse, cargar sus gastos y ver resúmenes, gráficos y una predicción del mes siguiente.”
2. **Programación e interfaz (30 s).** Mostrar `app.py` muy breve y la página en el navegador. Explicar que Streamlit convierte un script de Python en una página web, y que cada clic vuelve a ejecutar el archivo de arriba a abajo. El menú de la izquierda y los formularios están en `app.py`; los cálculos están en los otros archivos.
3. **Ciberseguridad (40 s).** Registrarse con un usuario nuevo (la contraseña se ve oculta). Abrir `usuarios.csv` y mostrar que no está la contraseña: aparecen una sal y un hash. Volver, intentar iniciar sesión con una contraseña incorrecta y mostrar que hay un máximo de 3 intentos. Entrar bien. Mencionar que cada usuario solo ve sus gastos y que las descripciones se limpian para evitar inyección CSV.
4. **Análisis de datos (50 s).** Ir a **Datos de ejemplo** y cargarlos (están marcados como `DATO DE EJEMPLO`). Mostrar **Mis gastos** y **Resumen**: total, promedio, mayor categoría, totales por categoría y por mes. Abrir **Gráficos** y señalar que son figuras de matplotlib, también guardadas como PNG.
5. **Inteligencia Artificial (30 s).** Ir a **Predicción IA**, tocar **Calcular predicción**. Mostrar el número, la tendencia y el gráfico con la recta. Aclarar que es una estimación simple y que necesita al menos 3 meses de datos.
7. **Cierre (15 s).** “El programa es simple a propósito: cada decisión se puede explicar. La interfaz está en `app.py` y la lógica, en tres archivos con un rol claro.”

## Cómo se relaciona con los 5 módulos

1. **Programación:** interfaz en `app.py` (variables, funciones, `if`, listas, diccionarios y formularios).
2. **Análisis de datos:** archivo CSV, cálculos y gráficos con matplotlib (`datos.py`), mostrados en la página.
3. **Inteligencia Artificial:** regresión lineal con scikit-learn (`ia.py`).
4. **Ciberseguridad:** hash con sal, validación, límite de 3 intentos, separación por usuario e inyección CSV (`seguridad.py` y partes de `datos.py` y `app.py`).
5. **Cloud y conectividad:** GitHub, `requirements.txt`, `.gitignore` y la guía para publicar (opcional) en Streamlit Community Cloud.
