# Guion de demostración y defensa · APE 007

**Estudiante:** Victor Fernando Roa Carrión. **Asignatura:** Simulación de Sistemas, quinto ciclo, Universidad Nacional de Loja. **Tema:** estimación de π mediante Monte Carlo. Duración propuesta: aproximadamente **7 minutos**, dentro del intervalo sugerido de 5 a 8 minutos. La guía no establece una duración específica.

Antes de grabar, abrir la raíz del proyecto en Visual Studio Code y una terminal PowerShell. Mantener visibles el README y los archivos indicados abajo. Los comandos parten de esa raíz. Ejecutar previamente todo el proyecto para disponer de las dependencias y evitar dedicar el video a descargas. Si se vuelve a ejecutar, mostrar los tiempos nuevos que aparezcan, sin prometer que se repetirán exactamente.

## 1. Presentación · 0:00 a 0:25

**Abrir:** `README.md`.

«Soy Victor Fernando Roa Carrión, estudiante de quinto ciclo de Computación de la Universidad Nacional de Loja. Presento la práctica 007 de Simulación de Sistemas, sobre estimación de π mediante Monte Carlo. Implementé el experimento en Python y Java y comparé su precisión y tiempo usando exactamente el mismo generador pseudoaleatorio».

## 2. Método y fórmula · 0:25 a 1:10

**Mostrar:** `resultados/graficos/simulacion_monte_carlo.png` y el fundamento del informe.

«Genero puntos con coordenadas entre cero y uno. El cuadrado tiene área uno y el cuarto de círculo tiene área π sobre cuatro. Un punto está dentro cuando x al cuadrado más y al cuadrado es menor o igual que uno. Por eso multiplico por cuatro la fracción de puntos dentro: π estimado igual a cuatro por Nc dividido para N. El error absoluto es la distancia entre esa estimación y el π de la biblioteca matemática. Aquí se muestran los 10 000 puntos completos de un experimento».

## 3. Generador compartido · 1:10 a 1:55

**Abrir en paralelo:** `python/generador.py` y `java/src/Generador.java`.

«En ambos lenguajes programé el mismo LCG. El nuevo estado es a por el estado anterior más c, módulo dos elevado a 32. Uso a=1664525, c=1013904223 y semilla predeterminada 42. Divido el estado para el módulo y obtengo un valor en [0,1). Cada punto consume dos valores consecutivos. Reinicio la semilla en cada tamaño y repetición. En Java uso long para que las operaciones enteras no se desborden. No basta con dar la misma semilla a los generadores estándar de lenguajes diferentes».

**Mostrar:** los primeros renglones de `resultados/secuencia_python.csv` y `resultados/secuencia_java.csv`. Con semilla 42, los primeros estados son 1083814273 y 378494188; si se ejecutó otra semilla, leer los valores de sus CSV.

## 4. Código Python y Java · 1:55 a 2:55

**Abrir:** `python/monte_carlo.py`, `python/main.py`, `java/src/MonteCarlo.java`, `java/src/Resultado.java` y `java/src/Main.java`.

«El módulo de simulación realiza el bucle y devuelve los conteos, la estimación, el error y el tiempo. El programa principal organiza los tamaños 1000, 10000, 100000 y 1000000 y exporta los resultados. En Java separé el generador, la simulación, el resultado y la ejecución. Los dos núcleos son escalares y aplican la misma condición. En Python mido con perf_counter y en Java con nanoTime. El intervalo medido excluye la escritura de CSV, los gráficos, la compilación y el arranque. Caliento cada programa con un millón de puntos antes de las cinco repeticiones medidas por tamaño».

## 5. Ejecución y validación · 2:55 a 4:05

**Ejecutar en PowerShell:**

```powershell
python ejecutar_todo.py
# Alternativa si la política del equipo permite ejecutar .ps1:
# .\ejecutar_todo.ps1
```

Mientras termina, explicar que el script comprueba las herramientas y las dependencias, ejecuta pruebas, compila Java y realiza todas las etapas. La instalación inicial puede requerir acceso a red. En este equipo la política restringió `.ps1`, por lo que se utiliza el ejecutor equivalente Python sin cambiar la política de seguridad. También están disponibles los comandos individuales del README.

Para una demostración por comandos individuales, con el entorno ya preparado:

```powershell
.\.venv\Scripts\python.exe python/test_monte_carlo.py
.\.venv\Scripts\python.exe python/main.py --semilla 42
javac -encoding UTF-8 -d java/bin java/src/*.java
java -cp java/bin Pruebas
java -cp java/bin Main --semilla 42
.\.venv\Scripts\python.exe comparar_resultados.py
.\.venv\Scripts\python.exe python/graficos.py
```

**Mostrar:** las cuatro filas de cada programa, las 14 pruebas Python, las 17 comprobaciones Java y `resultados/validacion_cruzada.txt`.

«La validación no compara únicamente π: comprueba los parámetros, los 20 estados enteros y valores normalizados, los conteos y todas las repeticiones. Además recalcula las estadísticas temporales a partir de las mediciones individuales. Los estados y conteos deben coincidir exactamente; para π y el error se usa una tolerancia absoluta de 10 a la menos 14».

## 6. Tabla y gráficos · 4:05 a 5:40

**Abrir:** `documentos/informe_resultados.md`, sección de resultados, y `resultados/comparacion_resultados.csv`.

«Esta tabla contiene los valores reales y las medias de cinco mediciones. Con semilla 42, los valores de π son 3,092; 3,1192; 3,14996 y 3,142712. El menor error de esa ejecución aparece con un millón de puntos y es aproximadamente 0,0011193464. Python y Java dan iguales resultados numéricos, mientras Java obtuvo menores tiempos en este equipo. Los tiempos dependen del hardware, del intérprete, de la JVM y de las condiciones de medición».

Si se cambió la semilla o el equipo, leer los resultados vigentes del informe regenerado, en lugar de repetir las cifras anteriores.

**Mostrar en orden:**

1. `simulacion_monte_carlo.png`: puntos dentro/fuera y geometría del cuarto de círculo.
2. `convergencia_pi.png`: estimaciones y referencia horizontal de π; eje N logarítmico.
3. `error_absoluto.png`: error observado y referencia de pendiente N⁻¹ᐟ². Esa referencia no es una garantía ni un ajuste.
4. `comparacion_tiempos.png`: medias de ambos lenguajes, con ejes logarítmicos para distinguir las escalas.

## 7. Comprobación complementaria y conclusiones · 5:40 a 7:00

**Abrir:** `resultados/experimento_semillas.txt` y `resultados/experimento_semillas.csv`.

«Aumentar N mejora la precisión esperada, pero no obliga a que cada error observado disminuya. Probé diez semillas con tres tamaños adicionales y encontré cinco aumentos en veinte transiciones. Con la semilla 5, el error aumenta de aproximadamente 0,001592654 a 0,001607346 y después a 0,004192654. Estas trayectorias del mismo generador son una comprobación descriptiva, no una certificación de independencia».

«Concluyo que Monte Carlo permite estimar π con una implementación sencilla y reproducible. La igualdad del generador permitió comparar los lenguajes controlando los puntos utilizados. La precisión típica mejora como uno sobre raíz de N, mientras el trabajo crece aproximadamente como N. Para reducir a la mitad el error típico se necesita cerca de cuatro veces más trabajo. Los archivos, gráficos y pruebas quedan disponibles para revisar la ejecución».

## Posibles preguntas del docente

| Pregunta | Respuesta breve |
| --- | --- |
| ¿Por qué se multiplica por cuatro? | El cuarto de círculo ocupa una fracción π/4 del cuadrado de área uno. |
| ¿Por qué no se usó un círculo completo? | El cuarto de círculo permite trabajar directamente con x e y en [0,1) y mantener la misma relación de áreas. |
| ¿La semilla es un número aleatorio? | Es el estado inicial determinista; repetirla con el mismo algoritmo reproduce la secuencia. |
| ¿Qué pasa si cambio la semilla? | Cambian los puntos y posiblemente el error; Python y Java seguirán coincidiendo si reciben la misma semilla válida. |
| ¿Por qué usar long en Java? | El estado supera el rango de int y el producto intermedio necesita más de 32 bits. |
| ¿La división es entera en Java? | No; se convierte el módulo o el denominador a double antes de dividir. |
| ¿Qué valores puede generar U? | Desde cero inclusive hasta un valor menor que uno; nunca uno. |
| ¿Por qué cinco repeticiones si π no cambia? | Sirven para observar variación del tiempo; la misma semilla mantiene iguales los resultados numéricos. |
| ¿Por qué calentar la JVM? | Para permitir que el JIT compile y optimice rutas frecuentes antes de medir. No garantiza por sí solo estabilización absoluta. |
| ¿Por qué fue más rápido Java? | Su JIT optimiza este bucle; Python procesa operaciones dinámicas por punto. Es una conclusión local de estas implementaciones. |
| ¿NumPy habría cambiado la comparación? | Una versión vectorizada sería otro experimento y debería presentarse por separado. Aquí se usó para estadísticas y gráficos. |
| ¿El mayor N siempre da menor error? | No. Mejora la precisión esperada, pero hay fluctuaciones; el complemento aporta contraejemplos medidos. |
| ¿Cómo verificó la igualdad? | Comparé parámetros, 20 estados y uniformes, conteos completos y resultados de todos los tamaños y repeticiones. |
| ¿Comparar 20 números prueba la calidad del LCG? | No. Ayuda a validar la implementación; la calidad y las dependencias requieren análisis estadísticos adicionales. |
| ¿Por qué no implementó M/M/1? | La referencia de la rúbrica contradice los objetivos y el procedimiento, que piden explícitamente estimar π mediante Monte Carlo. |
| ¿Qué limitaciones tiene el experimento temporal? | Un solo equipo, cinco repeticiones por tamaño, orden Python/Java fijo, sin aislamiento de carga ni control de frecuencia. |
| ¿Dónde está el video final? | Se grabará personalmente y su enlace se incorporará al espacio identificado en el informe. |
