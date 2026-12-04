# APE N.º 006 — Simulación

Proyecto académico en Python y Java para evaluar números de un generador congruencial lineal mediante Chi-cuadrado y Kolmogorov–Smirnov. Incluye dos configuraciones, gráficas de la distribución acumulada y una comparación real de estimación de π por Monte Carlo.

La guía original de siete páginas se conserva en la raíz. No hace falta renombrar la carpeta actualmente abierta en Visual Studio Code. El informe y las tablas se regeneran con los resultados obtenidos; los tiempos dependen del equipo y pueden variar entre ejecuciones.

## Estructura y responsabilidades

```text
ape_guia simulacion semana 6.pdf   Fuente de requisitos, sin modificar
python/
  main.py                        Argumentos, ejecución y CSV
  lcg.py                         Parámetros, validación y estados LCG
  pruebas_estadisticas.py         χ², D+, D−, KS, valores p y decisiones
  benchmark.py                   Monte Carlo y medición de tiempos
  graficos.py                    ECDF y uniforme teórica en PNG
  verificar.py                   11 pruebas básicas con unittest
  requirements.txt               Las tres dependencias de ejecución
java/
  ejecutar.ps1                   Compilación y ejecución con JDK
  lib/commons-math3-3.6.1.jar     Biblioteca numérica local
  src/main/java/ape006/
    Main.java                    Argumentos y ejecución de actividades
    LCG.java                     Parámetros y generador con long
    PruebasEstadisticas.java      Contrastes y valores p
    Benchmark.java               Monte Carlo y tiempos
    Salidas.java                 Exportación CSV y presentación
    Verificacion.java            50 comprobaciones básicas
  build/                         Clases compiladas, regenerables
resultados/
  python/                        Secuencias, parámetros, pruebas y tiempos
  java/                          Los mismos CSV de Java
  graficos/                      Dos gráficas ECDF en PNG
  comparacion/                   Tabla comparativa y validación cruzada
  verificacion_python.txt        Registro de las pruebas Python
  verificacion_java.txt          Registro de las pruebas Java
  entorno_java.txt               Versión del JDK utilizado
comparar_resultados.py           Valida CSV, secuencias, pruebas, π y tiempos
informe.py                       Redacción del informe con datos validados
informe_resultados.md            Resultados, análisis y cinco respuestas
ejecutar_todo.ps1                Flujo completo, secuencial y verificado
```

`.venv/` es el entorno local de ejecución; `tmp/` contiene solo material de revisión del PDF y verificaciones auxiliares. No forman parte del código de la práctica. No se necesita Maven: `javac` y una única biblioteca JAR resuelven la compilación.

## Requisitos e instalación

Se verificó con **Python 3.13.14**, **JDK 17.0.20.1**, Windows y PowerShell. Se requiere JDK **17 o posterior** con `java` y `javac` disponibles en PATH. Las versiones de NumPy, Matplotlib y SciPy están fijadas en `requirements.txt`; conviene utilizar Python 3.13 para reproducir el entorno validado. No se requiere una extensión específica de VS Code.

Desde la terminal PowerShell de VS Code, situada en la raíz:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r python/requirements.txt
```

No es necesario activar el entorno. La biblioteca Commons Math 3.6.1 ya está en `java/lib/`; si falta, `java/ejecutar.ps1` descarga esa versión desde Maven Central. Solo la instalación inicial necesita conexión. PyMuPDF se utilizó exclusivamente para inspeccionar el PDF; no es una dependencia del proyecto.

## Ejecutar todo

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ejecutar_todo.ps1
```

Este comando ejecuta las pruebas Python, la práctica Python, las comprobaciones Java, la práctica Java y la comparación, en ese orden. Guarda los registros de verificación y actualiza el informe. `-ExecutionPolicy Bypass` se aplica a ese proceso de PowerShell y permite ejecutar los scripts en equipos donde están bloqueados por defecto; no modifica la configuración permanente.

Si se utiliza otro intérprete con las dependencias instaladas:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ejecutar_todo.ps1 -Python python
```

## Ejecutar por separado

Python:

```powershell
.\.venv\Scripts\python.exe -X utf8 python/main.py
.\.venv\Scripts\python.exe -X utf8 python/verificar.py
```

Compilar y ejecutar Java:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File java/ejecutar.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File java/ejecutar.ps1 -Verificar
```

Comandos equivalentes sin el script, desde la raíz:

```powershell
javac -encoding UTF-8 -cp java/lib/commons-math3-3.6.1.jar -d java/build java/src/main/java/ape006/*.java
java '-Dfile.encoding=UTF-8' -cp 'java/build;java/lib/commons-math3-3.6.1.jar' ape006.Main
java '-Dfile.encoding=UTF-8' -cp 'java/build;java/lib/commons-math3-3.6.1.jar' ape006.Verificacion
```

El directorio `java/build` debe existir al usar `javac` directamente; el script lo crea. En Linux/macOS se usa `:` como separador del classpath y `python3` en lugar de la ruta del intérprete Windows. El código Java no depende de PowerShell.

Tras ejecutar ambas versiones con la misma configuración:

```powershell
.\.venv\Scripts\python.exe -X utf8 comparar_resultados.py
```

## Cambiar parámetros

Valores iniciales: semilla=42, a=1664525, c=1013904223, m=4294967296 y N=10000 para los contrastes. Se exporta X₁ como primer estado; X₀ es la semilla. El caso `deficiente` se ejecuta adicionalmente con semilla=1, a=1, c=0 y m=16: punto fijo de período 1.

Ambos ejecutables aceptan `--semilla`, `--a`, `--c`, `--m`, `--n` y `--salida`. Ejemplo alternativo con período 8, en carpetas separadas:

```powershell
.\.venv\Scripts\python.exe -X utf8 python/main.py --semilla 1 --a 5 --c 1 --m 8 --n 100 --salida tmp/alternativo/python
java '-Dfile.encoding=UTF-8' -cp 'java/build;java/lib/commons-math3-3.6.1.jar' ape006.Main --semilla 1 --a 5 --c 1 --m 8 --n 100 --salida tmp/alternativo/java
.\.venv\Scripts\python.exe -X utf8 comparar_resultados.py --python tmp/alternativo/python --java tmp/alternativo/java --salida tmp/alternativo/comparacion --informe tmp/alternativo/informe.md
```

El benchmark conserva los cuatro N pedidos por la guía y utiliza la configuración principal seleccionada. Las dos configuraciones estadísticas usan el `--n` indicado. El informe alternativo está separado del entregable inicial.

Se exige 0≤semilla,a,c<m, 2≤m≤2⁵³ y a(m−1)+c≤2⁶³−1 para evitar overflow en Java. Se rechazan muestras vacías, datos no finitos, valores fuera de [0,1) y N<50 en la ejecución completa. El generador y Monte Carlo aceptan N≥1; el mínimo de 50 pertenece a Chi-cuadrado. No se promete que cualquier configuración admitida tenga buen período.

## Salidas e interpretación

Cada carpeta de lenguaje contiene:

- `secuencia_principal.csv` y `secuencia_deficiente.csv`: índice desde 1, estado entero y U normalizado.
- `parametros.csv`: configuración exacta, N, α, intervalos y método del valor p KS.
- `frecuencias.csv`: límites de cada intervalo [inferior, superior), observada y esperada.
- `pruebas.csv`: χ², gl, p χ², D+, D−, KS, p KS, decisiones e interpretaciones.
- `benchmark.csv`: N puntos, conteo dentro, π, error absoluto y mediana de tiempo en segundos.
- `mediciones.csv`: las cinco mediciones individuales por tamaño, en segundos.

Las imágenes están en `resultados/graficos/ecdf_principal.png` y `ecdf_deficiente.png`. La tabla exigida está en `resultados/comparacion/tabla_comparativa.csv` y `.md`; `validacion.csv` registra las comprobaciones cruzadas. Las escrituras sustituyen los archivos anteriores, sin añadir registros duplicados.

H0 afirma uniformidad U(0,1). Con α=0,05, p≥0,05 implica **no rechazar H0** y p<0,05 implica rechazarla. No rechazar no demuestra que H0 sea verdadera. Estos contrastes de uniformidad marginal no demuestran independencia completa ni aleatoriedad verdadera.

Para KS se comparan ambos lados de la ECDF. SciPy calcula la supervivencia de la distribución de tamaño finito; Commons Math calcula su CDF, aproximada mediante Pelz-Good para N grande. Se permiten diferencias absolutas de 10⁻⁷ en p KS, 10⁻¹⁰ en p χ² y 10⁻¹² en estadísticos. Los estados y U se comparan exactamente después de leer los CSV. Java trata el subdesbordamiento extremo de p KS mediante una cota de cola; en otras colas muy pequeñas, `1−CDF` puede perder precisión relativa. Un 0 numérico no significa probabilidad matemática nula. El informe explica estas limitaciones.

La medición comprende generación LCG y Monte Carlo; excluye compilación, arranque JVM, archivos, gráficos y consola. Se usan tres calentamientos de un millón de puntos y la mediana de cinco repeticiones por tamaño. N representa puntos y se generan 2N números. No se presupone qué lenguaje será más rápido.

## Comprobaciones y cumplimiento de la guía

Las siete páginas se revisaron antes de programar y se contrastaron de nuevo al finalizar. La guía no distribuye actividades distintas por lenguaje: ambos implementan LCG y los dos contrastes; Python produce la gráfica y el comparador verifica los resultados. La interpretación mínima del requisito de π es Monte Carlo, documentada en el informe. La sección de evaluación no contiene rúbrica ni puntajes.

| Requisito de la guía | Archivo o evidencia | Estado |
|---|---|---|
| Objetivos: generar, contrastar, interpretar y comparar (p. 1) | Ambos programas e `informe_resultados.md` | Cumplido |
| Python, Java y herramientas de cálculo (p. 2) | `python/requirements.txt`, JDK y `java/lib/` | Cumplido |
| H0/H1 y α=0,05 (p. 2) | Módulos de pruebas e informe | Cumplido |
| Fórmulas LCG, χ², KS; gl=9 (p. 3) | `lcg.py`, `LCG.java`, módulos de pruebas | Cumplido |
| Parámetros, 10000 números, vista previa y almacenamiento (p. 4) | `parametros.csv`, dos `secuencia_*.csv` por lenguaje | Cumplido |
| Diez intervalos, Oᵢ/Eᵢ, χ², p y decisión (pp. 4–5) | `frecuencias.csv` y `pruebas.csv` por lenguaje | Cumplido |
| Ordenación, D+/D−, D, p, decisión y gráfica KS (p. 5) | Módulos de pruebas y dos PNG en `resultados/graficos/` | Cumplido |
| Misma secuencia con mismos parámetros (p. 6) | `comparar_resultados.py`, `validacion.csv`: 20000 estados y U por lenguaje | Verificado |
| Tabla N, π, error, tiempo Python/Java para cuatro N (p. 6) | `tabla_comparativa.csv`, `.md`, CSV de tiempos | Verificado |
| Comparar configuraciones (objetivo 5) | Principal y deficiente en CSV, gráficos e informe | Cumplido |
| Conclusiones sustentadas (p. 6) | Informe generado desde datos validados | Cumplido |
| Cinco preguntas de control (p. 6) | Sección 7 del informe | Cumplido |
| Evaluación y bibliografía (p. 6) | Se conserva lo indicado; sin rúbrica ni referencias inventadas | Revisado |
| Elaboración/aprobación (pp. 6–7) | PDF original conservado | Revisado; sin requisito de código |
| Modularidad, entradas y casos límite solicitados | 11 pruebas Python, 50 comprobaciones Java y validación cruzada | Verificado |

Las pruebas incluyen secuencia conocida, módulo pequeño y período 8, punto fijo, cero, overflow, módulo máximo, intervalos y frontera próxima a 1, empates y ambos lados de KS, N=1 en KS, muestras inválidas, umbral p=0,05 y conteos Monte Carlo contrastados con pares generados por separado. Los estadísticos también se contrastan con las funciones de referencia de las bibliotecas. Los registros de pruebas y el informe acompañan esta entrega. No quedan requisitos de implementación pendientes.
