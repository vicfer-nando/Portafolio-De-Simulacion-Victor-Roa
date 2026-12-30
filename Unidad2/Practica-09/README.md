# Práctica 09: generación de variables aleatorias por aceptación-rechazo

## Inicio rápido en GNU/Linux

Requisitos recomendados en Ubuntu 24.04 — Bash y Python 3.12 con venv y pip. Desde la raíz del repositorio:

```bash
bash Unidad2/Practica-09/linux.sh
```

Desde `Practica-09` basta con `bash linux.sh`. El script prepara un entorno virtual local. La primera instalación requiere acceso a los paquetes. Genera tablas y figuras en `resultados/` sin abrir ventanas.


Proyecto académico de simulación en Python que implementa explícitamente el método de Von Neumann. Estudia dos densidades objetivo en [0,1], la variación de la aceptación con el número de candidatos y el efecto de elegir una propuesta más próxima al objetivo.

La aplicación de consola ejecuta toda la práctica sin interacción manual, conserva cada decisión y produce tablas, comprobaciones estadísticas y seis figuras. Los resultados de ejemplo incluidos en `resultados/` proceden de una ejecución real con semilla 42.

## Objetivos

- Comprender la envolvente y justificar matemáticamente la distribución de los aceptados.
- Implementar un único algoritmo para distintas densidades y propuestas.
- Evaluar exactamente N candidatos por experimento y medir aceptación y rechazo.
- Comparar momentos muestrales y acumuladas con sus valores teóricos.
- Producir resultados reproducibles y verificables desde una terminal GNU/Linux.

## Fundamento matemático

Sean f la densidad objetivo y g una densidad propuesta normalizada de la que se pueden generar candidatos. Se necesita una constante finita M que cumpla:

$$f(x)\le M g(x)\quad\text{en todo el soporte de }f.$$

La propuesta debe cubrir el soporte objetivo, con g(x)>0 donde f(x)>0. Ambas densidades deben poder evaluarse. Para densidades normalizadas, necesariamente M≥1. La menor constante válida es el supremo del cociente f/g.

Se genera un candidato X con densidad g y un uniforme U independiente de X. Se calcula:

$$R=\frac{f(X)}{M g(X)}.$$

Si U≤R, se acepta X; si U>R, se rechaza. La envolvente garantiza 0≤R≤1. Una envolvente inválida genera un error explícito: el programa nunca recorta artificialmente R para disimularlo.

Para un conjunto A:

$$P(X\in A,\mathrm{aceptar})=\frac{1}{M}\int_A f(x)\,dx.$$

Al integrar sobre todo el soporte se obtiene P(aceptar)=1/M. Por tanto, la densidad condicional de los aceptados es f. Las eficiencias son:

$$E=\frac{N_A}{N}\,100,\qquad E_T=\frac{1}{M}\,100.$$

N es el número **total de candidatos**, NA el número de aceptados y NR el número de rechazados. Siempre se comprueba NA+NR=N. La diferencia entre eficiencias se expresa como |E−ET| en **puntos porcentuales**.

## Distribuciones y experimentos

Todas las densidades siguientes valen cero fuera de [0,1].

| Actividad | Objetivo f(x) | Propuesta g(x) | M mínimo | Razón R(x) | Eficiencia teórica |
|---|---|---|---:|---|---:|
| Principal | 2x | 1 | 2 | x | 50 % |
| Complementaria | 3x² | 1 | 3 | x² | 33.3333 % |
| Análisis de propuestas | 2x | 0.5+x | 4/3 | 2x / [(4/3)(0.5+x)] | 75 % |

Las dos primeras actividades ejecutan tres simulaciones independientes: N=1000, 5000 y 10000. El experimento complementario de análisis ejecuta **otras dos simulaciones independientes**, de 10000 candidatos cada una, con objetivo 2x y las dos propuestas. Su simulación uniforme no reutiliza la muestra principal de 10000 candidatos. En total se evalúan 52000 candidatos en ocho experimentos.

Para la propuesta alternativa:

$$\int_0^1(0.5+x)\,dx=1,\quad G_2(x)=\frac{x+x^2}{2},\quad X=\frac{\sqrt{1+8V}-1}{2}.$$

V y U proceden de flujos separados. Se aplica la inversa únicamente a la **propuesta**. Los valores de las distribuciones objetivo se obtienen mediante aceptación-rechazo.

El cociente 2x/(0.5+x) es creciente: su derivada es 1/(0.5+x)²>0. Su máximo en x=1 es 4/3, de modo que la envolvente alternativa es (4/3)(0.5+x). La envolvente uniforme es la constante 2. La primera deja menos área excedente sobre f y permite aumentar la aceptación teórica del 50 % al 75 %.

La densidad 3x² alcanza altura 3 en x=1. Con propuesta uniforme requiere M=3 y presenta menor eficiencia que 2x. Estas constantes se comprueban analíticamente en todo el soporte, incluidos los extremos; no se infieren solamente de los candidatos visitados o de una malla.

## Algoritmo y reproducibilidad

```text
Recibir N, f, g y una envolvente válida M
Inicializar aceptados = 0 y rechazados = 0
Repetir exactamente N veces:
    Generar X con densidad g
    Generar U uniforme independiente de X
    Calcular f(X), g(X) y R = f(X)/(M*g(X))
    Si U <= R:
        Guardar X, U y R como aceptado
        Incrementar aceptados
    En otro caso:
        Guardar X, U y R como rechazado
        Incrementar rechazados
Comprobar aceptados + rechazados = N
Calcular E = (aceptados/N)*100 y ET = (1/M)*100
```

La implementación genera dos vectores de longitud N y usa la máscara `U <= R`. Cada posición equivale a una iteración del pseudocódigo. Los contadores se obtienen contando la máscara y su complemento. No hay un bucle para alcanzar N aceptados, ni se reemplazan los rechazos.

La semilla predeterminada es 42. Se utiliza `SeedSequence(semilla).spawn(8)` para los ocho experimentos; cada secuencia hija genera otras dos mediante `spawn(2)`, una para los candidatos y otra para U. El generador se fija explícitamente como PCG64. Esto proporciona flujos pseudoaleatorios separados y reproducibles, sin reiniciar la misma semilla en cada simulación. Las claves de cada flujo, su orden, las constantes y las versiones se registran en `configuracion.json`.

La reproducción numérica exige conservar semilla, diseño, orden de experimentos, algoritmo y versiones numéricas. Los PNG pueden diferir en detalles de renderizado entre versiones de dependencias gráficas; las tablas y decisiones son la referencia para auditar el experimento.

## Tecnologías y requisitos

- GNU/Linux, especialmente Ubuntu o Debian.
- Python 3.10 a 3.13, con `venv` y `pip`. Las cuatro versiones están configuradas en la matriz de integración continua.
- NumPy 2.2.6: uniformes, generadores y operaciones vectoriales.
- Matplotlib 3.10.3: figuras PNG a 200 ppp.
- SciPy 1.15.3: comprobaciones estadísticas, sin sustituir la generación.
- Pandas 2.2.3: tablas y exportación CSV.
- Biblioteca estándar: `argparse`, `pathlib`, `json`, `dataclasses` y `unittest`.

Las dependencias directas se fijan en `requirements.txt` y tienen versiones compatibles con el intervalo de Python declarado. No se necesitan cuadernos, un IDE ni servicios externos. La ejecución predeterminada usa el backend **Agg** y funciona sin escritorio gráfico.

## Instalación en Ubuntu o Debian

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip
```

Comprobar que `python3 --version` corresponde al intervalo admitido. Si la distribución ofrece otra versión, utilizar una versión compatible de Python y su paquete `venv` correspondiente.

Desde la raíz del portafolio, para instalar manualmente:

```bash
cd Unidad2/Practica-09
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

## Ejecución

```bash
python main.py
```

Se ejecutan todas las actividades y se crean los resultados en `resultados/`, relativa al directorio desde el que se invoca el programa. La carpeta se crea si no existe. Una nueva ejecución en la misma carpeta sobrescribe los doce archivos de salida.

```bash
python main.py --semilla 123 --salida resultados/semilla_123
python main.py --help
```

| Argumento | Valor predeterminado | Significado |
|---|---|---|
| `--semilla` | `42` | Entero no negativo para reproducir los experimentos |
| `--salida` | `resultados` | Directorio de los CSV, JSON y PNG; admite rutas con espacios entre comillas |
| `--mostrar` | Desactivado | Guarda las figuras y abre ventanas mediante TkAgg |

Para visualizar ventanas en Linux:

```bash
sudo apt install -y python3-tk
python main.py --mostrar
```

La opción requiere Tk instalado para el intérprete utilizado y una sesión gráfica disponible, con acceso a una pantalla mediante el entorno de escritorio o una conexión gráfica configurada. Una terminal remota o un servidor sin pantalla deben usar la ejecución predeterminada. No basta instalar Tk si no hay una pantalla accesible. Cerrar las ventanas permite terminar la ejecución interactiva.

## Estructura

```text
.
├── main.py
├── simulacion/
│   ├── __init__.py
│   ├── distribuciones.py        # Densidades, acumuladas y propuestas
│   ├── aceptacion_rechazo.py    # Razón general y decisiones
│   ├── experimentos.py          # Flujos independientes, tablas y exportación
│   ├── estadisticas.py          # Momentos y prueba KS
│   └── graficas.py              # Seis figuras; backend Agg/TkAgg
├── tests/
│   ├── test_distribuciones.py
│   ├── test_aceptacion_rechazo.py
│   ├── test_estadisticas.py
│   └── test_experimentos.py
├── resultados/                  # Ejemplo real, semilla 42
├── docs/
│   └── preguntas_control.md
├── .github/workflows/linux.yml
├── requirements.txt
├── .gitignore
└── README.md
```

## Archivos generados

| Archivo en `resultados/` | Contenido |
|---|---|
| `histograma_distribucion_principal.png` | Densidad de los aceptados y curva 2x, para los tres N |
| `aceptados_rechazados_principal.png` | Todos los pares (X,U), en verde/rojo, y frontera U=X |
| `histograma_distribucion_complementaria.png` | Densidad de los aceptados y curva 3x², para los tres N |
| `aceptados_rechazados_complementaria.png` | Todos los pares (X,U) y frontera U=X² |
| `comparacion_eficiencias.png` | Ambas actividades y sus referencias teóricas |
| `comparacion_propuestas.png` | Eficiencias experimentales/teóricas, densidades y envolventes |
| `resultados_principal.csv` | N, aceptados, rechazados, eficiencias y diferencia absoluta |
| `resultados_complementaria.csv` | Los mismos indicadores para 3x² |
| `comparacion_propuestas.csv` | Propuesta, M e indicadores del experimento separado |
| `comparacion_estadistica.csv` | Momentos, errores porcentuales, KS D y valor p de los ocho experimentos |
| `muestras_generadas.csv` | Auditoría de los 52000 candidatos, incluidos todos los rechazos |
| `configuracion.json` | Semilla, tamaños, constantes, claves de flujos y parámetros |

`muestras_generadas.csv` contiene nueve columnas: `experimento`, `distribucion_objetivo`, `distribucion_propuesta`, `numero_candidatos`, `numero_candidato` (desde 1 dentro de cada experimento), `X`, `U`, `razon_aceptacion` y `estado` (`aceptado` o `rechazado`). Los CSV utilizan UTF-8, coma como separador y punto decimal. Se conservan 17 dígitos significativos para los valores flotantes. Para una lectura exacta de ida y vuelta en Pandas, usar `pd.read_csv(ruta, float_precision="round_trip")`.

Los histogramas usan únicamente aceptados, normalización de densidad y 30 intervalos comunes en [0,1]. Las dispersiones muestran todos los candidatos; no hay submuestreo. El proyecto usa `pathlib` y no requiere archivos de otras prácticas.

## Resultados experimentales reales: semilla 42

### Distribución principal: f(x)=2x, propuesta uniforme, M=2

| Número de candidatos | Aceptados | Rechazados | Eficiencia experimental (%) | Eficiencia teórica (%) | Diferencia absoluta (puntos porcentuales) |
| --- | --- | --- | --- | --- | --- |
| 1000 | 540 | 460 | 54.000000 | 50 | 4.000000 |
| 5000 | 2510 | 2490 | 50.200000 | 50 | 0.200000 |
| 10000 | 4950 | 5050 | 49.500000 | 50 | 0.500000 |

### Distribución complementaria: f(x)=3x², propuesta uniforme, M=3

| Número de candidatos | Aceptados | Rechazados | Eficiencia experimental (%) | Eficiencia teórica (%) | Diferencia absoluta (puntos porcentuales) |
| --- | --- | --- | --- | --- | --- |
| 1000 | 348 | 652 | 34.800000 | 33.333333 | 1.466667 |
| 5000 | 1718 | 3282 | 34.360000 | 33.333333 | 1.026667 |
| 10000 | 3343 | 6657 | 33.430000 | 33.333333 | 0.096667 |

### Experimento complementario de análisis: elección de propuesta

Dos simulaciones adicionales con objetivo 2x y N=10000 cada una:

| Distribución propuesta | M | Número de candidatos | Aceptados | Rechazados | Eficiencia experimental (%) | Eficiencia teórica (%) | Diferencia absoluta (puntos porcentuales) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| g(x) = 1 | 2.000000 | 10000 | 5053 | 4947 | 50.530000 | 50 | 0.530000 |
| g(x) = 0.5 + x | 1.333333 | 10000 | 7590 | 2410 | 75.900000 | 75 | 0.900000 |

Las pequeñas diferencias respecto de las tasas teóricas son fluctuaciones de muestreo. En el experimento de propuestas se observaron 25.37 puntos porcentuales adicionales de aceptación con la alternativa. El aumento teórico es de 25 puntos porcentuales. No se midieron tiempos de ejecución: la mayor aceptación no prueba una aceleración, pues la raíz cuadrada y la evaluación de la propuesta también tienen un costo.

### Comparación estadística

Las acumuladas teóricas son F₁(x)=x² y F₂(x)=x³ en [0,1]; ambas valen 0 para x<0 y 1 para x>1. Las medias teóricas son 2/3 y 3/4; las varianzas son 1/18 y 3/80. Se calcula varianza experimental con **ddof=0** y, para cada momento, error porcentual absoluto = 100·|experimental−teórico|/|teórico|.

Extracto real de las simulaciones de 10000 candidatos con propuesta uniforme:

| Distribución objetivo | Media experimental | Media teórica | Varianza experimental (ddof=0) | Varianza teórica | KS D | KS valor p |
| --- | --- | --- | --- | --- | --- | --- |
| f(x) = 2x | 0.661744 | 0.666667 | 0.056017 | 0.055556 | 0.015056 | 0.209646 |
| f(x) = 3x² | 0.747121 | 0.750000 | 0.037833 | 0.037500 | 0.018115 | 0.219969 |

Los ocho resultados completos y sus errores porcentuales se encuentran en [comparacion_estadistica.csv](resultados/comparacion_estadistica.csv).

La prueba bilateral de **Kolmogórov-Smirnov** compara la acumulada empírica de los aceptados con la acumulada teórica especificada, sin estimar parámetros desde la muestra. El estadístico D es su máxima distancia absoluta. El valor p es, bajo la hipótesis nula y las condiciones del test, la probabilidad de obtener un estadístico tan grande o mayor que el observado. No es la probabilidad de que la hipótesis nula sea verdadera. Un valor p elevado no demuestra que las distribuciones sean idénticas.

La prueba es complementaria: el programa y las pruebas automatizadas no fallan por cruzar un umbral arbitrario de p. Si no hay aceptados, los indicadores experimentales y KS se marcan como no disponibles (`NaN` en memoria, campos vacíos en CSV). Con un solo aceptado se informa la limitación; la varianza descriptiva con ddof=0 es cero y KS se puede calcular.

## Figuras de la ejecución de ejemplo

![Histogramas de la distribución principal](resultados/histograma_distribucion_principal.png)

![Aceptados y rechazados de la distribución principal](resultados/aceptados_rechazados_principal.png)

![Histogramas de la distribución complementaria](resultados/histograma_distribucion_complementaria.png)

![Aceptados y rechazados de la distribución complementaria](resultados/aceptados_rechazados_complementaria.png)

![Comparación de eficiencias](resultados/comparacion_eficiencias.png)

![Influencia de las propuestas y sus envolventes](resultados/comparacion_propuestas.png)

## Interpretación y precisión

La forma creciente de los histogramas y los momentos observados son compatibles con las densidades estudiadas. La justificación del método proviene de la distribución condicional demostrada anteriormente, y las estadísticas aportan comprobaciones adicionales sobre la implementación.

La incertidumbre típica de la proporción aceptada es √(p(1−p)/N), con p=1/M. En general disminuye como 1/√N. Sin embargo, el error observado no tiene por qué disminuir de forma monótona: para 2x, la diferencia de eficiencia fue 0.20 puntos con N=5000 y 0.50 puntos con N=10000. Esto es compatible con experimentos independientes y no implica un fallo del algoritmo. Aumentar N tampoco modifica la eficiencia teórica.

## Comparación con la Transformada Inversa

| Aspecto | Aceptación-rechazo | Transformada Inversa |
|---|---|---|
| Información necesaria | Densidad evaluable, propuesta generable y envolvente válida | Acumulada y su inversa evaluable |
| Generación | Candidatos y uniforme independiente para decidir | X=F⁻¹(V) |
| Rechazos | Sí; aceptación teórica 1/M para densidades normalizadas | No |
| Dificultad habitual | Hallar una buena propuesta y una cota global | Obtener o evaluar la inversa |
| Casos favorables | Densidades complejas con envolventes sencillas | Inversas disponibles a bajo costo |

Para estos objetivos se conocen las inversas √V y V^(1/3), por lo que la inversión directa sería sencilla. El propósito de esta práctica es estudiar aceptación-rechazo; esas inversas del objetivo no se emplean en la implementación. La inversión de G₂ sí se utiliza para generar candidatos de la propuesta alternativa dentro del mismo algoritmo.

## Pruebas y validación

```bash
python -m unittest discover -s tests -v
python -m pip check
```

La batería de 36 pruebas incluye pares (X,U) conocidos y casos de igualdad en la frontera, soporte de todas las densidades, normalización, acumuladas completas, máximos analíticos, inversión de la propuesta, rechazo de N/M inválidos, detección de envolventes inválidas y partición completa de candidatos.

También comprueba reproducibilidad, separación de los flujos, momentos conocidos, casos de muestra vacía/unitaria, ejecución desde otro directorio, creación de una salida inexistente con espacios, exportación de las 52000 decisiones y decodificación real de los seis PNG. La integración se ejecuta en un subproceso sin variables de pantalla. Las tolerancias de aceptación usan seis desviaciones típicas binomiales más el margen de un candidato, con semillas fijas; no se impone una tasa exacta ni un umbral de valor p.

La verificación local se realizó en Windows con Python 3.13.14 en un entorno virtual limpio. Las 36 pruebas finalizaron correctamente y `pip check` no encontró dependencias incompatibles. Se ejecutaron la aplicación completa y las pruebas en una copia temporal con solo los archivos publicables; los doce resultados regenerados coincidieron byte por byte con el ejemplo. Se revisaron visualmente las seis figuras. **No se realizó una prueba real en GNU/Linux: este entorno no dispone de Linux ni WSL instalado.** La visualización interactiva en Linux queda pendiente de validación en una sesión con pantalla.

El flujo [.github/workflows/linux.yml](.github/workflows/linux.yml) está configurado para `push` y `pull_request`, con ejecutor Ubuntu y Python 3.10, 3.11, 3.12 y 3.13. Instala dependencias, ejecuta `pip check`, las pruebas y toda la aplicación con Agg; después comprueba PNG, CSV, JSON y contadores. **Su ejecución en GitHub Actions está pendiente** hasta publicar el repositorio y producir un evento. No requiere credenciales o servicios adicionales.

## Conclusiones

El núcleo común genera ambas distribuciones mediante decisiones explícitas y conserva evidencia de cada aceptación y rechazo. Con la propuesta uniforme, M explica las tasas teóricas del 50 % y del 33.33 %. La propuesta creciente reduce la constante del objetivo 2x a 4/3 y eleva su aceptación teórica al 75 %, como ilustra el experimento separado.

Una mayor cantidad de candidatos reduce la incertidumbre típica, sin garantizar una mejora en cada realización. La elección de propuesta debe considerar tanto la cota de f/g como el costo de generar candidatos. Los resultados de ejemplo pueden regenerarse con un único comando y consultarse directamente en el repositorio.

Las ocho respuestas conceptuales están en [Preguntas de control](docs/preguntas_control.md).
