# Práctica N.º 08: Generación de variables aleatorias mediante Transformada Inversa

## Inicio rápido en GNU/Linux

Requisitos recomendados en Ubuntu 24.04 — Bash y Python 3.12 con venv y pip. Desde la raíz del repositorio:

```bash
bash Unidad2/Practica-08/linux.sh
```

Desde `Practica-08` basta con `bash linux.sh`. El script prepara un entorno virtual local. La primera instalación requiere acceso a los paquetes. Consulta los CSV y las figuras en `resultados/`.


Proyecto académico de Simulación desarrollado en Python para generar una muestra uniforme y transformarla en variables exponenciales. La aplicación de consola realiza cinco actividades en orden, compara los resultados con la teoría y guarda datos y gráficas regenerables.

## Objetivos

- Generar 10 000 uniformes en el intervalo abierto `(0,1)` mediante NumPy.
- Aplicar explícitamente la Transformada Inversa de la distribución exponencial.
- Comparar histogramas normalizados, momentos y errores porcentuales.
- Estudiar las tasas `λ = 0.5`, `1.0` y `2.0` usando los mismos uniformes.
- Mantener un experimento reproducible y ejecutable en GNU/Linux sin un IDE.

## Fundamento matemático

### Transformada Inversa

Si `U ~ U(0,1)` y `F` es la acumulada de una distribución continua y estrictamente creciente sobre su soporte, entonces `X = F⁻¹(U)` sigue esa distribución, pues:

```text
P(X ≤ x) = P(F⁻¹(U) ≤ x) = P(U ≤ F(x)) = F(x).
```

### Distribución uniforme

En el intervalo unitario la densidad es `f(u) = 1`, y fuera de él es cero. Los intervalos de igual longitud tienen la misma probabilidad; un valor exacto tiene probabilidad cero.

```text
E[U] = 1/2 = 0.5
Var(U) = 1/12 ≈ 0.0833333333
```

Se utiliza un generador local `Generator(PCG64(semilla))`. NumPy genera números en `[0,1)`; si aparece un cero, se vuelve a muestrear únicamente esa posición. Así se garantiza `0 < U < 1` sin recortar los valores ni alterar el estado aleatorio global.

### Distribución exponencial

Para una tasa real y finita `λ > 0`:

```text
f(x) = λ exp(-λx),          x ≥ 0; f(x) = 0 para x < 0
F(x) = 1 - exp(-λx),       x ≥ 0; F(x) = 0 para x < 0
```

Al despejar `x` en `u = 1 - exp(-λx)`:

```text
1 - u = exp(-λx)
ln(1 - u) = -λx
X = -ln(1 - U) / λ
```

La implementación es `-np.log1p(-u) / tasa`. `log1p` evalúa el logaritmo con mayor precisión cerca de cero. No se utiliza un generador exponencial directo. Se comprueban los dominios de entrada y la finitud y no negatividad de la salida.

| Lambda | Media teórica `1/λ` | Varianza teórica `1/λ²` |
|---:|---:|---:|
| 0.5 | 2.00 | 4.00 |
| 1.0 | 1.00 | 1.00 |
| 2.0 | 0.50 | 0.25 |

Si `x` representa unidades de tiempo, `λ` se expresa en eventos por unidad de tiempo; la media tiene unidades de tiempo y la varianza tiene unidades de tiempo al cuadrado. No se asume una unidad física específica.

### Medidas experimentales

```text
media = sum(xᵢ) / N
varianza = sum((xᵢ - media)²) / N
error porcentual = |experimental - teórico| / |teórico| × 100
```

Se usa consistentemente la varianza poblacional `ddof=0`, porque se describe la dispersión de todo el conjunto simulado. La corrección `ddof=1` se reserva para estimar de forma insesgada una varianza desconocida a partir de una muestra. Con `ddof=0`, el sesgo esperado relativo es `-1/N`, pequeño para `N = 10 000`.

## Tecnologías y requisitos GNU/Linux

- Ubuntu, Debian u otra distribución GNU/Linux con Python **3.10 o posterior**.
- Python 3, NumPy 2.2.6, Pandas 2.2.3 y Matplotlib 3.10.1.
- `venv` y `pip` para instalar las dependencias dentro del proyecto.
- `unittest`, incluido en Python, para ejecutar las pruebas.
- No se necesita escritorio para la ejecución predeterminada: Matplotlib utiliza `Agg`.

Las versiones directas se fijan en `requirements.txt`. La configuración de cada ejecución registra las versiones efectivas. Para reproducir exactamente la muestra se deben conservar la semilla, el tamaño, el generador y las versiones; no se promete identidad binaria de las imágenes entre entornos.

## Estructura

```text
.
├── main.py                         # CLI y ejecución de las cinco actividades
├── simulacion/
│   ├── __init__.py
│   ├── distribuciones.py          # Uniformes y transformación explícita
│   ├── estadisticas.py            # Momentos, errores y tablas Pandas
│   └── graficas.py                # Histogramas y densidades teóricas
├── tests/
│   ├── __init__.py
│   ├── test_distribuciones.py
│   ├── test_estadisticas.py
│   └── test_integracion.py
├── resultados/                    # Ejecución auténtica de ejemplo
├── docs/
│   └── preguntas_control.md
├── requirements.txt
├── README.md
└── .gitignore
```

## Instalación en Ubuntu o Debian

Instalar las herramientas del sistema:

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip
python3 --version
```

Se requiere Python 3.10 o posterior. Si la distribución incluye una versión anterior, se debe actualizar a una versión de la distribución que cumpla el requisito.

Desde la raíz del portafolio, para instalar manualmente:

```bash
cd Unidad2/Practica-08
```

Crear y activar un entorno virtual, y luego instalar las dependencias locales:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

No se utiliza `sudo pip` ni una instalación global de paquetes de Python.

## Ejecución

Desde la raíz del repositorio y con el entorno activado:

```bash
python main.py
```

No se solicita entrada manual. Se ejecutan las actividades 1 a 5 con `N = 10 000` y semilla `42`. La terminal muestra configuración, estadísticas uniformes, los primeros diez valores exponenciales, cantidad de datos, tablas de momentos y errores, interpretación y rutas de salida.

Opciones disponibles:

```bash
python main.py --help
python main.py --semilla 123
python main.py --n 20000 --semilla 42 --salida resultados/experimento_n20000
```

`--n` exige un entero positivo y `--semilla` un entero no negativo. Cada ejecución reemplaza los archivos de la carpeta elegida. Para conservar el ejemplo incluido, elegir otra carpeta mediante `--salida`. Las rutas relativas se interpretan desde el directorio de ejecución; `pathlib` gestiona los directorios y archivos.

### Mostrar ventanas de gráficas

En una sesión de escritorio GNU/Linux con acceso al servidor gráfico y soporte de Tk:

```bash
sudo apt install -y python3-tk
python main.py --mostrar
```

Esta opción selecciona `TkAgg`, guarda primero los resultados y después abre las tres figuras. Cerrar las ventanas para finalizar. Si falta el escritorio o Tk, se informa el problema. En servidores, sesiones sin pantalla o ejecución automatizada, utilizar `python main.py`; los PNG se generan sin ventanas.

## Archivos generados

La carpeta `resultados/` se crea automáticamente si no existe. Los archivos contienen datos reales de la ejecución, sin ajustes para acercarlos artificialmente a la teoría.

| Archivo | Contenido |
|---|---|
| [histograma_uniforme.png](resultados/histograma_uniforme.png) | Histograma uniforme normalizado y densidad teórica igual a uno. |
| [histograma_exponencial.png](resultados/histograma_exponencial.png) | Histograma para `λ = 0.5` y curva `λ exp(-λx)`. |
| [comparacion_lambda.png](resultados/comparacion_lambda.png) | Histogramas y curvas para las tres tasas, con bordes y escalas comunes. |
| [comparacion_estadistica.csv](resultados/comparacion_estadistica.csv) | Tres filas y siete columnas: lambda, momentos teóricos y experimentales, errores porcentuales de media y varianza. |
| [muestras_generadas.csv](resultados/muestras_generadas.csv) | 10 000 filas; columnas `uniforme`, `exponencial_lambda_0.5`, `exponencial_lambda_1.0` y `exponencial_lambda_2.0`. Cada fila comparte el mismo uniforme. |
| [configuracion.json](resultados/configuracion.json) | Tamaño, semilla, tasas, generador, `ddof`, versiones y backend. |

Los CSV están codificados en UTF-8, separados por comas y usan punto decimal. No incluyen una columna de índice. Se conserva la precisión numérica de exportación; el redondeo a seis decimales solo afecta la presentación en terminal.

Las imágenes se guardan a 200 dpi. En la comparación, los 80 intervalos comunes incluyen toda la muestra de cada tasa. El panel derecho amplía el rango de 0 a 6 unidades de tiempo sin volver a calcular la densidad ni descartar datos del cálculo. El panel izquierdo conserva la cola completa.

### Visualización del ejemplo

![Histograma de uniformes y densidad teórica](resultados/histograma_uniforme.png)

![Histograma exponencial por Transformada Inversa para lambda igual a 0.5](resultados/histograma_exponencial.png)

![Comparación de las tres tasas exponenciales con rango completo y ampliación](resultados/comparacion_lambda.png)

## Resultados e interpretación

La ejecución de ejemplo utiliza `N = 10 000`, semilla `42`, PCG64, NumPy 2.2.6, Pandas 2.2.3 y Matplotlib 3.10.1. Los valores siguientes se calcularon ejecutando el programa; están redondeados para su lectura.

La muestra uniforme tuvo media **0.497122** frente a 0.5 y varianza **0.083063** frente a 0.083333. Sus errores porcentuales fueron **0.575680 %** y **0.324410 %**, respectivamente. El histograma oscila alrededor de la densidad constante igual a uno.

| Lambda | Media teórica | Media experimental | Varianza teórica | Varianza experimental | Error media (%) | Error varianza (%) |
|---:|---:|---:|---:|---:|---:|---:|
| 0.5 | 2.000000 | 1.987719 | 4.000000 | 4.064723 | 0.614071 | 1.618068 |
| 1.0 | 1.000000 | 0.993859 | 1.000000 | 1.016181 | 0.614071 | 1.618068 |
| 2.0 | 0.500000 | 0.496930 | 0.250000 | 0.254045 | 0.614071 | 1.618068 |

Para `λ = 0.5`, los primeros diez valores generados fueron:

```text
2.974052, 1.155635, 3.912296, 2.390476, 0.197823,
7.428177, 2.863753, 3.084160, 0.274192, 1.197078
```

Las medias exponenciales quedaron ligeramente por debajo de sus valores teóricos, y las varianzas ligeramente por encima. Las diferencias son compatibles con la variabilidad muestral: no se impone igualdad exacta con la teoría. El histograma para `λ = 0.5` aproxima la curva decreciente y conserva una cola hacia tiempos largos. La comparación muestra que tasas mayores concentran los tiempos más cerca de cero. Estos resultados describen esta ejecución y cambiarán si se modifica la semilla o el tamaño.

Al reutilizar los uniformes se cumple `Xλ = X1/λ`: las medias observadas se escalan por `1/λ` y las varianzas por `1/λ²`. Por ello, los errores porcentuales de cada momento coinciden entre las tasas, salvo redondeo. Las tres muestras son dependientes; no representan tres repeticiones independientes.

## Pruebas automatizadas

Con el entorno virtual activado, ejecutar desde la raíz:

```bash
python -m unittest discover -s tests -v
```

Las pruebas verifican el tamaño predeterminado, el intervalo abierto, el remuestreo de ceros, el aislamiento del generador, la reproducibilidad, la fórmula inversa y su recuperación mediante la acumulada, los extremos numéricos, la finitud y los dominios inválidos. También comprueban media, varianza poblacional, errores, tablas y valores teóricos conocidos.

La proximidad estadística se evalúa con una semilla fija y tolerancias de cinco errores estándar asintóticos. Para la exponencial, el error estándar de la media es `1/(λ√N)` y el de la varianza es aproximadamente `√(8/N)/λ²`. Para la uniforme se usan `Var(U)=1/12` y el cuarto momento central `1/80`. Son controles de coherencia, no una prueba formal de bondad de ajuste ni una garantía para cualquier semilla.

Las pruebas de integración ejecutan el programa en una copia temporal con solo el código necesario. Comprueban creación de carpetas, opciones de consola, muestras, estadísticas recalculadas desde los CSV, configuración y archivos PNG decodificables con buena resolución. No modifican el ejemplo conservado en `resultados/`.

### Validación realizada y alcance

- **31 pruebas aprobadas** mediante `unittest`, incluyendo la ejecución completa en la copia aislada.
- Ejecución principal completada con 10 000 filas de muestras, tres PNG, dos CSV y el registro de configuración.
- Instalación verificada en un entorno virtual sin acceso a paquetes globales; `python -m pip check` terminó sin incompatibilidades.
- Inspección visual de las tres gráficas de ejemplo completada.
- Validación local en Windows con Python 3.13.14 y las versiones fijadas en `requirements.txt`.
- En la [validación del portafolio](https://github.com/vicfer-nando/Portafolio-De-Simulacion-Victor-Roa/actions/runs/52693246349), el APE 08 se ejecutó correctamente en Ubuntu 24.04 con Python 3.12 mediante `bash linux.sh` y las pruebas de `tests/`. Matplotlib usó el backend `Agg` para guardar las figuras sin pantalla. La prueba no cubre las ventanas interactivas de un escritorio Linux.

## Conclusiones

La Transformada Inversa convierte probabilidades uniformes en tiempos exponenciales mediante una expresión matemática verificable. Los histogramas permiten comparar el comportamiento experimental con la densidad teórica, y los errores cuantifican las diferencias de los momentos en una muestra finita.

Una tasa mayor concentra los tiempos en intervalos más próximos a cero, reduce la media de forma inversa y la varianza de forma inversa al cuadrado. La semilla permite reproducir el experimento y la reutilización de uniformes hace explícita la relación de escala entre tasas.

La ejecución automática, los módulos separados, las pruebas con biblioteca estándar y los resultados regenerables permiten estudiar y presentar cada actividad por separado. Las respuestas conceptuales y ejemplos de aplicación se encuentran en [Preguntas de control](docs/preguntas_control.md).
