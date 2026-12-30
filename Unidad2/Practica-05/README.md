# Práctica N.º 05: Implementación y análisis del Generador Congruencial Lineal en Python y Java

## Inicio rápido en GNU/Linux

En Ubuntu 24.04 se recomienda Bash, Python 3.12 con venv y pip, y JDK 17. Desde la raíz del repositorio:

```bash
bash Unidad2/Practica-05/linux.sh
```

Desde `Practica-05` basta con `bash linux.sh`. El script prepara un entorno virtual local. La primera instalación requiere acceso a los paquetes. Compara Python y Java en `resultados/`.


Proyecto académico de Simulación con dos aplicaciones de consola independientes.
Cada una genera sus secuencias mediante la recurrencia LCG, calcula estadísticas,
exporta CSV, demuestra las propiedades del período y dibuja sus propios PNG sin
escritorio gráfico. Un tercer programa compara los resultados auténticos de ambas.

## Objetivos

- Comprender e implementar el LCG explícitamente en Python y Java.
- Reproducir experimentos con semillas distintas y verificar todas sus observaciones.
- Analizar momentos, pares consecutivos, limitaciones y período del generador.
- Distinguir una demostración matemática de una comprobación experimental limitada.

## Fundamento matemático

```text
X(n+1) = (a * X(n) + c) mod m
U(n)   = X(n) / m
```

| Parámetro | Valor predeterminado | Función |
|---|---:|---|
| a | 1664525 | Multiplicador del estado anterior |
| c | 1013904223 | Incremento del generador mixto |
| m | 4294967296 = 2^32 | Módulo y cantidad de estados posibles |
| X0 | 12345 | Estado inicial del experimento principal |
| X0 alternativo | 54321 | Estado inicial del segundo experimento |
| N | 10000 | Observaciones por semilla y lenguaje |

X0 no se cuenta como observación. Se calcula primero X1 y luego se registra X1/m.
Los estados cumplen 0 ≤ X(n) < m y los valores normalizados 0 ≤ U(n) < 1.
No se usan generadores aleatorios de bibliotecas para sustituir esta recurrencia.

```text
estado ← semilla
para observación desde 1 hasta N:
    estado ← (a * estado + c) mod m
    normalizado ← estado / m  [división real]
    guardar observación, estado, normalizado
```

La referencia continua U(0,1) tiene media 0.5, varianza 1/12 y desviación
sqrt(1/12) ≈ 0.2886751346. El LCG realmente produce valores de la rejilla discreta
{0, 1/m, ..., (m−1)/m}. Sobre un ciclo completo uniforme de esta rejilla, la media
es (m−1)/(2m) y la varianza es (m²−1)/(12m²). La referencia continua es una
aproximación muy cercana para m=2^32, no una afirmación de continuidad real.

La varianza experimental es **poblacional**: Σ(U−media)²/N. Los errores porcentuales
son |media−0.5|/0.5 × 100 y |varianza−1/12|/(1/12) × 100.
La correlación es la de Pearson entre los vectores U[0:N−1] y U[1:N], centrados
con sus respectivas medias. No se define si hay menos de dos pares o varianza cero;
se exporta una celda vacía en ese caso.

## Implementaciones y tecnologías

**Python 3.10 o posterior:** enteros de precisión arbitraria para la recurrencia,
`argparse`, `csv`, `unittest` y módulos pequeños. Matplotlib usa el backend `Agg`
y NumPy define los intervalos uniformes del histograma. Las estadísticas usan
`math.fsum` y dos pasadas para reducir errores numéricos.

**Java JDK 17 o posterior:** bibliotecas estándar; clases separadas para el generador,
estadísticas, período y gráficas. `BufferedImage`, AWT, `Graphics2D` e `ImageIO`
producen PNG sin Python. No requiere Maven, Gradle ni bibliotecas adicionales.
La estadística utiliza suma compensada y dos pasadas.

En Java todos los parámetros, estados y semillas son `long`. El módulo se define
como `1L << 32`; `^` sería XOR y un `int` no puede representar el módulo.
La normalización convierte explícitamente a `double` antes de dividir.
El constructor comprueba con `Math.multiplyExact` y `Math.addExact` el máximo
`a * (m−1) + c`, por lo que rechaza configuraciones que desborden un `long`.
Con los parámetros predeterminados ese máximo es 7149081450614098, menor que
9223372036854775807 (`Long.MAX_VALUE`).
Los CSV usan `Double.toString` (independiente de la configuración regional), y
los formatos de consola y ejes usan `Locale.ROOT`.

Ambas clases permiten parametrizar a, c y m mediante su API: 2 ≤ m ≤ 2^32,
0 ≤ a,c < m, semilla en [0,m) y operación segura en `long`. Los experimentos
de consola mantienen a,c,m fijos. N se limita a 1..1000000 para acotar recursos.
Las dos semillas deben ser diferentes. Reiniciar restaura la semilla del constructor.
Los métodos de siguiente normalizado avanzan un estado; no son consultas del estado actual.

## Estructura

```text
python/
  main.py, lcg.py, estadisticas.py, graficas.py, periodo.py
  tests/test_lcg.py, tests/test_integracion.py
java/
  src/Main.java, GeneradorLCG.java, Estadisticas.java, Graficas.java, AnalisisPeriodo.java
  tests/PruebasLCG.java
scripts/
  ejecutar_todo.sh, comparar_resultados.py, verificar_salidas.py, actualizar_readme.py
resultados/
  python/, java/, comparacion/
docs/
  preguntas_control.md, validacion.md
.github/workflows/linux.yml
requirements.txt
```

## Instalación en Ubuntu y Debian

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip openjdk-17-jdk
```

Desde la raíz del portafolio, para instalar manualmente:

```bash
cd Unidad2/Practica-05
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

Se requiere Python ≥ 3.10, JDK ≥ 17 y Bash. Ejecute los comandos individuales
desde la raíz del repositorio. Todas las rutas de ejemplos son relativas.

## Ejecución individual

Python realiza automáticamente los dos experimentos:

```bash
python python/main.py
python python/main.py --help
```

Java también realiza los dos experimentos de manera independiente:

```bash
mkdir -p java/build
javac -encoding UTF-8 -d java/build java/src/*.java
java -Djava.awt.headless=true -cp java/build Main
java -Djava.awt.headless=true -cp java/build Main --help
```

Ambos aceptan las mismas opciones. Ejemplo de una ejecución personalizada y su comparación:

```bash
python python/main.py --semilla 7 --semilla-alternativa 8 --cantidad 500 --salida resultados/experimento_python
java -Djava.awt.headless=true -cp java/build Main --semilla 7 --semilla-alternativa 8 --cantidad 500 --salida resultados/experimento_java
python scripts/comparar_resultados.py --python resultados/experimento_python --java resultados/experimento_java --salida resultados/experimento_comparacion
```

No mezcle ejecuciones con configuraciones distintas. El comparador verifica los
metadatos `configuracion.csv` antes de comparar y rechaza las inconsistencias.
Cada ejecución escribe los archivos correspondientes a su configuración; no borra
archivos de experimentos anteriores. Use carpetas separadas para conservarlos.

## Ejecución conjunta

Con `.venv` previamente configurado:

```bash
bash scripts/ejecutar_todo.sh
python scripts/verificar_salidas.py
```

El script no recibe argumentos: ejecuta las dos semillas y N predeterminados.
Encuentra la raíz aunque se invoque desde otra carpeta, utiliza `.venv/bin/python`,
compila Java en una carpeta temporal que elimina al terminar, ejecuta ambos programas
y genera la comparación. Comprueba herramientas y se detiene ante errores.
No instala paquetes ni solicita privilegios administrativos.

Para comparar resultados existentes sin regenerarlos:

```bash
python scripts/comparar_resultados.py
```

## Resultados auténticos de ejemplo

Se conservan cuatro secuencias completas: dos semillas por dos lenguajes,
10000 observaciones en cada archivo. Las tablas siguientes se extraen de los
CSV generados; el script de actualización solo sustituye los bloques delimitados.

```bash
python scripts/actualizar_readme.py
```

### Primeras 20 observaciones de la semilla principal

<!-- INICIO_OBSERVACIONES -->
| n | X Python | X Java | U Python | U Java | Coincidencia |
| --- | --- | --- | --- | --- | --- |
| 1 | 87628868 | 87628868 | 0.020402685739099979 | 0.02040268573909998 | sí |
| 2 | 71072467 | 71072467 | 0.016547848237678409 | 0.01654784823767841 | sí |
| 3 | 2332836374 | 2332836374 | 0.54315579449757934 | 0.5431557944975793 | sí |
| 4 | 2726892157 | 2726892157 | 0.63490405608899891 | 0.6349040560889989 | sí |
| 5 | 3908547000 | 3908547000 | 0.91002951376140118 | 0.9100295137614012 | sí |
| 6 | 483019191 | 483019191 | 0.11246166913770139 | 0.11246166913770139 | sí |
| 7 | 2129828778 | 2129828778 | 0.49588940525427461 | 0.4958894052542746 | sí |
| 8 | 2355140353 | 2355140353 | 0.54834884428419173 | 0.5483488442841917 | sí |
| 9 | 2560230508 | 2560230508 | 0.59610011707991362 | 0.5961001170799136 | sí |
| 10 | 3364893915 | 3364893915 | 0.78345041605643928 | 0.7834504160564393 | sí |
| 11 | 171172990 | 171172990 | 0.039854317437857389 | 0.03985431743785739 | sí |
| 12 | 3194601925 | 3194601925 | 0.74380122241564095 | 0.743801222415641 | sí |
| 13 | 4148119648 | 4148119648 | 0.96580936759710312 | 0.9658093675971031 | sí |
| 14 | 316399679 | 316399679 | 0.073667540913447738 | 0.07366754091344774 | sí |
| 15 | 3004788882 | 3004788882 | 0.69960692944005132 | 0.6996069294400513 | sí |
| 16 | 1976948425 | 1976948425 | 0.46029417426325381 | 0.4602941742632538 | sí |
| 17 | 1702883732 | 1702883732 | 0.39648351538926363 | 0.39648351538926363 | sí |
| 18 | 4121112547 | 4121112547 | 0.95952128688804805 | 0.959521286888048 | sí |
| 19 | 1744294886 | 1744294886 | 0.40612530102953315 | 0.40612530102953315 | sí |
| 20 | 4092090893 | 4092090893 | 0.95276415650732815 | 0.9527641565073282 | sí |
<!-- FIN_OBSERVACIONES -->

La [tabla CSV de primeras observaciones](resultados/comparacion/primeras_20_observaciones.csv)
contiene las primeras 20 filas de **cada** semilla e identifica el experimento.

### Estadísticas de ambas implementaciones

<!-- INICIO_ESTADISTICAS -->
| Semilla | Indicador | Python | Java |
| --- | --- | --- | --- |
| 12345 | cantidad | 10000 | 10000.0 |
| 12345 | minimo | 5.908263847231865e-05 | 5.908263847231865E-5 |
| 12345 | maximo | 0.9999259654432535 | 0.9999259654432535 |
| 12345 | media | 0.4987698479698971 | 0.4987698479698971 |
| 12345 | varianza | 0.08301176684699318 | 0.08301176684699318 |
| 12345 | desviacion | 0.2881176267551036 | 0.2881176267551036 |
| 12345 | error_media_pct | 0.2460304060205809 | 0.2460304060205809 |
| 12345 | error_varianza_pct | 0.3858797836081729 | 0.3858797836081729 |
| 12345 | correlacion | -0.015313329079647744 | -0.015313329079647742 |
| 54321 | cantidad | 10000 | 10000.0 |
| 54321 | minimo | 7.83910509198904e-05 | 7.83910509198904E-5 |
| 54321 | maximo | 0.9998461836948991 | 0.9998461836948991 |
| 54321 | media | 0.49886969981957224 | 0.49886969981957224 |
| 54321 | varianza | 0.08358832806562101 | 0.08358832806562101 |
| 54321 | desviacion | 0.2891164610768834 | 0.2891164610768834 |
| 54321 | error_media_pct | 0.22606003608555136 | 0.22606003608555136 |
| 54321 | error_varianza_pct | 0.30599367874522 | 0.30599367874522 |
| 54321 | correlacion | -0.0019678461731448007 | -0.0019678461731448007 |
<!-- FIN_ESTADISTICAS -->

Todos los indicadores, incluyendo mínimo, máximo, desviación y errores porcentuales,
están en [la comparación estadística](resultados/comparacion/comparacion_estadistica.csv).
Una diferencia de redondeo en la última cifra de la correlación es admisible:
se comparan los indicadores con tolerancias absoluta y relativa de 1e-12.

### Comparación completa

<!-- INICIO_COMPARACION -->
```text
Semilla 12345: comparadas=10000; coincidencias=10000; diferencias=0; porcentaje=100.00 %; primera diferencia=ninguna.
Semilla 54321: comparadas=10000; coincidencias=10000; diferencias=0; porcentaje=100.00 %; primera diferencia=ninguna.
Estados enteros: igualdad exacta; U: igualdad de double tras interpretar los decimales.
Estadísticas: tolerancias absoluta y relativa 1e-12; se recalculan desde cada CSV.
Resultado final: CORRECTO
```
<!-- FIN_COMPARACION -->

El [CSV completo](resultados/comparacion/comparacion_completa.csv) conserva ambas
versiones de cada observación. El [resumen](resultados/comparacion/resumen_comparacion.txt)
indica recuentos, porcentaje y primera diferencia, si existe. El comparador exige
igualdad exacta de estados, índices y cantidad. Reinterpreta los decimales como
`double`, evitando confundir ceros finales o notación científica con discrepancias.
La exportación de Python conserva 17 cifras significativas y la de Java permite
recuperar el mismo `double`; en estas secuencias los valores normalizados son
exactamente representables en binario. También verifica la recurrencia y X/m,
y recalcula las estadísticas desde cada archivo. Un fallo devuelve un código no cero.

### Gráficas

Las gráficas de secuencia muestran solo las primeras 200 observaciones, aunque se
generan 10000. Los histogramas usan 20 intervalos en [0,1], densidad
frecuencia/(N × ancho) y referencia f(u)=1. Las dispersiones usan los 9999 pares
consecutivos. La comparación de semillas y lenguajes muestra las primeras 80.

| Python: semilla 12345 | Java: semilla 12345 |
|---|---|
| ![Secuencia Python](resultados/python/secuencia.png) | ![Secuencia Java](resultados/java/secuencia.png) |
| ![Histograma Python](resultados/python/histograma.png) | ![Histograma Java](resultados/java/histograma.png) |
| ![Dispersión Python](resultados/python/dispersion.png) | ![Dispersión Java](resultados/java/dispersion.png) |
| ![Semillas Python](resultados/python/comparacion_semillas.png) | ![Semillas Java](resultados/java/comparacion_semillas.png) |

La semilla alternativa tiene sus propias gráficas de [Python](resultados/python/semilla_54321/)
y [Java](resultados/java/semilla_54321/): secuencia, histograma y dispersión.
Las imágenes se generan a partir de las observaciones reales de cada implementación.

![Superposición de Python y Java para las dos semillas](resultados/comparacion/comparacion_python_java.png)

## Período mediante Hull-Dobell

El período es la cantidad de estados del ciclo antes de repetirlo. En un LCG
mixto el período es completo, igual a m para toda semilla, si se cumplen:

1. gcd(c,m)=1.
2. Cada factor primo de m divide a a−1.
3. Si 4 divide a m, entonces 4 divide a a−1.

Aquí m=2^32 tiene como único factor primo a 2. El incremento 1013904223 es
impar, así que gcd(c,m)=1. Además a−1=1664524=4 × 416131 es divisible por 2
y por 4. Se cumplen las tres condiciones: el período teórico es **4294967296
estados**, para ambas semillas. Los dos programas verifican estas condiciones
mediante código y las explican en sus archivos `analisis_periodo.txt`.

Se comprueba que no se repitan estados en las primeras 10000 observaciones de
cada semilla. Esta muestra limitada no demuestra el período completo. No se
intenta recorrer ni almacenar los más de cuatro mil millones de estados.

## Experimentos complementarios de ciclos pequeños

Con a=5, c=1, m=16 y X0=0 se observa:

```text
0 → 1 → 6 → 15 → 12 → 13 → 2 → 11 → 8 → 9 → 14 → 7 → 4 → 5 → 10 → 3 → 0
```

El primer cero es X0 y el último detecta el retorno: transitorio 0, inicio de
ciclo 0 y longitud de ciclo 16. También satisface Hull-Dobell.

Con a=2, c=0, m=16 y X0=1:

```text
1 → 2 → 4 → 8 → 0 → 0
```

Los cuatro estados 1,2,4,8 son transitorios. El ciclo comienza en 0 y tiene
longitud 1. Los cinco estados distintos visitados no constituyen un período
de cinco. La detección registra la primera posición de cada estado para separar
el tramo transitorio del ciclo. Solo admite módulos pequeños (hasta 100000);
estos experimentos no reemplazan el análisis matemático del generador principal.

## Semillas, interpretación y limitaciones

Una misma semilla y parámetros reproducen exactamente la secuencia en ambos
lenguajes. Cambiar la semilla altera el punto de partida, conservando el período
completo. En este generador todas las semillas corresponden a posiciones del mismo
ciclo; no se debe suponer que son secuencias independientes.

Las dos medias se aproximan a 0.5 y las varianzas a 1/12. La correlación de
rezago 1 es pequeña en estas muestras. Esto describe los experimentos, pero
no prueba uniformidad, independencia ni buena calidad general. Un histograma
o una dispersión visualmente uniforme tampoco lo demuestra.

Los LCG presentan estructuras de retícula en dimensiones superiores y sus bits
bajos pueden tener ciclos mucho más cortos que el estado completo. Este trabajo
no aplica baterías exhaustivas de pruebas estadísticas ni estudia todos los rezagos.
El algoritmo es determinista y predecible: **no debe usarse en criptografía**.
Es útil para comprender la generación pseudoaleatoria y para simulaciones académicas
que reconozcan estas limitaciones.

## Pruebas automatizadas

```bash
python -m unittest discover -s python/tests -v
mkdir -p java/build
javac -encoding UTF-8 -d java/build java/src/*.java java/tests/*.java
java -Djava.awt.headless=true -cp java/build PruebasLCG
python -m pip check
```

Las pruebas cubren 10000 estados por semilla, valores de referencia, fórmula,
rangos, reproducibilidad, reinicio, validación, prevención de desbordamientos,
estadística conocida, Hull-Dobell y ciclos con transitorios. Java comprueba su
recurrencia con `BigInteger` como oráculo de prueba y usa comprobaciones explícitas,
sin depender de `-ea`. También se prueban los CSV con configuración regional alemana.

La integración exige JDK, copia solo los componentes publicables a una carpeta
temporal con espacios, compila y ejecuta ambos programas desde cero, decodifica
sus PNG, verifica todos los estados de las dos semillas y comprueba que el
comparador rechace alteraciones y truncamientos. No modifica los resultados de ejemplo.

## Validación y GitHub Actions

En la [validación del portafolio](https://github.com/vicfer-nando/Portafolio-De-Simulacion-Victor-Roa/actions/runs/52693246349), el APE 05 se ejecutó correctamente en Ubuntu 24.04 con Python 3.12 y JDK 17. El trabajo ejecuta `bash linux.sh`, verifica las salidas y corre las pruebas de Python y Java. Consulta el [registro de validación](docs/validacion.md) para ver las comparaciones por semilla.

El [flujo del portafolio](../../.github/workflows/ape-ubuntu.yml) se inicia manualmente desde GitHub Actions. El archivo local `.github/workflows/linux.yml` describe pruebas adicionales para una publicación independiente de esta práctica.

## Conclusiones

Las implementaciones independientes permiten reproducir el mismo experimento y
detectar diferencias de tipos, exportación o indexación. La comparación completa
es más sólida que comprobar solo las primeras 20 filas. El período completo se
justifica con Hull-Dobell; la ausencia de repeticiones en una muestra aporta una
verificación adicional limitada. Cambiar de semilla permite experimentar con
otro punto del ciclo, conservando la reproducibilidad y sin asegurar independencia.

Consulte las [cinco preguntas de control y sus respuestas](docs/preguntas_control.md).
