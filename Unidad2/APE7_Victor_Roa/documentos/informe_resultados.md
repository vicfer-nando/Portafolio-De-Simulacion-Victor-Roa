# Actividad Práctico-Experimental Nro. 007

## 1. Datos generales

| Campo | Información |
| --- | --- |
| Universidad | Universidad Nacional de Loja |
| Facultad | Facultad de la Energía, las Industrias y los Recursos Naturales No Renovables (FEIRNNR) |
| Carrera y ciclo | Computación, quinto ciclo |
| Asignatura | Simulación de Sistemas (la guía abrevia «Simulación») |
| Estudiante | Victor Fernando Roa Carrión |
| Docente | José O. Guamán Q. |
| Unidad 2 | Generación de números pseudoaleatorios y generación de variables aleatorias |
| Práctica | Nro. 007 |
| Tema | Estimación de resultados mediante el método de Monte Carlo |
| Fechas de la guía | 12 y 13 de noviembre de 2026 |
| Horario | Jueves 10h30 a 11h30; viernes 07h30 a 09h30 |
| Lugar y tiempo planificado | Aula; 3 horas |
| Ejecución documentada | 12/11/2026 11:03:06 (America/Guayaquil, UTC−5) |

La guía oficial de cuatro páginas es la fuente principal. El resultado de aprendizaje R2 pide interpretar resultados de simulación con solidaridad, transparencia, responsabilidad y honestidad. Se documentan únicamente ejecuciones reales. La rúbrica menciona M/M/1, pero los objetivos y el procedimiento establecen la estimación de π por Monte Carlo; por coherencia se desarrolla esta última práctica.

## 2. Objetivos

**Objetivo general oficial:** aplicar el método de Monte Carlo para obtener aproximaciones numéricas mediante experimentos aleatorios.

1. Implementar un experimento Monte Carlo.
2. Analizar la influencia del tamaño de muestra sobre el error.
3. Comparar resultados obtenidos en Python y Java.

Como requisito de implementación cruzada, obtener dos programas funcionales que produzcan la misma secuencia al utilizar iguales parámetros.

## 3. Materiales y herramientas

Se utilizó un computador con **AMD Ryzen 7 7435HS**, arquitectura AMD64 y 16 procesadores lógicos. Sistema observado: `Windows-11-10.0.26200-SP0`. Se empleó la carpeta de trabajo abierta en Visual Studio Code; su CLI reportó la versión 1.146.0 durante esta preparación. La compilación y ejecución se realizaron desde terminal, sin depender del IDE.

Herramientas de cálculo realmente utilizadas: Python 3.13.14, NumPy 2.5.1, Pandas 3.0.5 y Matplotlib 3.11.2; JDK/OpenJDK Temurin 17, con la versión exacta registrada a continuación. `unittest` y las bibliotecas estándar de Java se usaron para pruebas y exportación. NumPy se empleó para estadísticas y gráficos; no se vectorizó el núcleo de la comparación de tiempos. No se requieren dependencias externas de Java.

```text
Fecha UTC: 2026-11-12T16:03:07.327683400Z
Java: 17.0.20.1+1
VM: OpenJDK 64-Bit Server VM
Proveedor: Eclipse Adoptium
SO: Windows 11 10.0
Arquitectura: amd64
Procesadores logicos: 16
Calentamientos: 5
Repeticiones: 5
```

Se creó un entorno virtual local. La primera instalación de dependencias falló por restricción de acceso a sockets; el reintento con acceso autorizado a la red completó la instalación dentro de `.venv`. No se modificaron configuraciones globales. La consulta CIM de CPU y memoria fue denegada; se obtuvo el modelo del procesador mediante una lectura del registro y la información portable de Python/Java. No se afirma una cantidad de RAM no verificada.

## 4. Fundamento teórico

### 4.1. Monte Carlo y números pseudoaleatorios

Monte Carlo aproxima cantidades numéricas a partir de muestras y promedios. En un computador se utilizan secuencias deterministas pseudoaleatorias: una semilla permite repetir exactamente el experimento. La calidad de la distribución y las dependencias entre valores influyen en la validez de la aproximación.

Se implementó el generador congruencial lineal (LCG):

$$X_{n+1}=(1664525X_n+1013904223)\bmod 4294967296,\qquad U_n=X_n/4294967296.$$

La semilla de esta ejecución es **42** (valor predeterminado: 42). Los estados satisfacen 0 ≤ X < 2³² y los valores normalizados pertenecen a [0,1). Cada punto consume dos valores consecutivos: x=U₂ᵢ₋₁, y=U₂ᵢ. El primer valor exportado corresponde a X₁, después de actualizar X₀. Se reinicia el generador en cada tamaño y en cada repetición.

El LCG es adecuado para esta comparación didáctica y no es criptográficamente seguro. Su periodo finito y estructura pueden producir dependencias; la coincidencia de secuencias demuestra reproducibilidad, pero no certifica independencia estadística. En Java se emplea `long`: el máximo producto más incremento es menor que 7,15×10¹⁵, muy por debajo de 2⁶³−1. La conversión X/2³² es representable exactamente en `double`, porque X tiene a lo sumo 32 bits significativos. Ambos lenguajes usan aritmética binaria de doble precisión para las coordenadas y la estimación.

### 4.2. Fundamento geométrico y probabilístico

El cuadrado [0,1)×[0,1) tiene área 1. El cuarto de círculo de radio 1 en ese cuadrado tiene área π/4. Si los puntos son uniformes e idealmente independientes, la probabilidad de cumplir x²+y² ≤ 1 es p=π/4. La fracción observada Nc/N estima esa probabilidad, por lo que:

$$\widehat{\pi}=4\frac{N_c}{N},\qquad E_{abs}=|\pi-\widehat{\pi}|.$$

Se utilizan `math.pi` y `Math.PI` como referencias numéricas de doble precisión. Incluir la frontera mediante ≤ no modifica el área en el modelo continuo.

### 4.3. Tamaño de muestra, error y costo

Para indicadores independientes de pertenencia, Var(Nc/N)=p(1−p)/N y el error estándar de π estimado es 4√(p(1−p)/N). El orden típico es O(1/√N), bajo los supuestos de muestreo adecuados. Se trata de precisión esperada, no de una cota exacta para el error observado del LCG. Para reducir aproximadamente a la mitad el error típico hacen falta cuatro veces más puntos. El núcleo tiene costo temporal O(N) y memoria auxiliar O(1); la visualización almacena solamente 10 000 puntos. Una trayectoria puede presentar aumentos locales del error.

## 5. Procedimiento y metodología

1. Se leyó completamente la guía, se conservó el PDF original y se comprobó la disponibilidad de Python, Java y javac. La bibliografía de la guía también remite a las diapositivas de la semana 6.
2. Se separaron los módulos Python, las clases Java, los resultados y los documentos en subcarpetas de la raíz existente, evitando duplicar el proyecto en una carpeta adicional.
3. Se implementó el mismo LCG con a=1664525, c=1013904223 y m=4294967296. Las semillas válidas son enteros de 0 a 4294967295.
4. Python y Java generan dos coordenadas por punto y contabilizan la condición x²+y² ≤ 1. Se validan tamaños positivos; Python restringe N al mismo rango entero admitido por Java.
5. Se ejecutaron pruebas de estados conocidos, rango, reproducibilidad, entradas inválidas, fórmulas, conteos y exportaciones. Se compiló Java con `javac -encoding UTF-8 -d java/bin java/src/*.java`.
6. En cada proceso se realizaron **5 calentamientos con N=1 000 000** antes de medir los cuatro tamaños. Esto permite que la JVM compile y optimice rutas frecuentes. No constituye una demostración de estabilización completa del JIT.
7. Para cada N se midieron **5 repeticiones**, siempre reiniciando la semilla. Se usó `time.perf_counter()` en Python y `System.nanoTime()` en Java. Se midió la inicialización local del generador, la generación de puntos, la clasificación y la estimación. La validación de entradas se hace antes; el constructor repite una comprobación constante de semilla en ambos lenguajes. El cálculo del error, los objetos de resultado, E/S, gráficos, calentamientos, compilación e inicio de procesos quedan fuera del intervalo.
8. Se exportaron todas las mediciones individuales, la media, la mediana y la desviación estándar muestral (n−1). Las repeticiones con igual semilla sirven para medir tiempo; no son muestras estadísticas independientes de π. Python se ejecutó antes que Java, secuencialmente y en el mismo equipo, sin controles de afinidad, frecuencia o carga exclusiva.
9. Se contrastaron los parámetros, los 20 estados y uniformes, los conteos y las fórmulas. La tolerancia absoluta para π y error es 10⁻¹⁴, con tolerancia relativa cero. Los uniformes se comparan exactamente después de leer los CSV con conversión de ida y vuelta.
10. Se generaron cuatro gráficos con Matplotlib a 200 ppp. Finalmente se ejecutó un complemento con diez semillas y N=1000, 10000 y 100000, sin sustituir los experimentos obligatorios. Los scripts automatizan las etapas y regeneran este informe y el README a partir de los nuevos CSV.

Fragmento esencial del LCG en Python (`python/generador.py`):

```python
def siguiente_estado(self):
    self.estado = (A * self.estado + C) % M
    return self.estado
```

El núcleo de Python (`python/monte_carlo.py`) utiliza:

```python
for _ in range(n):
    x = generador.uniforme()
    y = generador.uniforme()
    if x * x + y * y <= 1.0:
        dentro += 1
pi_estimado = 4.0 * (dentro / n)
```

El núcleo equivalente de Java (`java/src/MonteCarlo.java`) es:

```java
for (int i = 0; i < n; i++) {
    double x = generador.uniforme();
    double y = generador.uniforme();
    if (x * x + y * y <= 1.0) dentro++;
}
double piEstimado = 4.0 * (dentro / (double) n);
```

## 6. Resultados y análisis

### 6.1. Tabla principal solicitada por la guía

Los valores de π y error son comunes después de verificar la coincidencia de ambos lenguajes. Los tiempos son **promedios de 5 mediciones reales**, en milisegundos; los CSV conservan más cifras que esta presentación.

| N | π estimado | Error absoluto | Tiempo Python (ms) | Tiempo Java (ms) |
| --- | --- | --- | --- | --- |
| 1 000 | 3.092000000 | 0.049592653590 | 0.420920 | 0.005200 |
| 10 000 | 3.119200000 | 0.022392653590 | 4.244740 | 0.051460 |
| 100 000 | 3.149960000 | 0.008367346410 | 42.336960 | 0.518320 |
| 1 000 000 | 3.142712000 | 0.001119346410 | 417.302360 | 5.167460 |

### 6.2. Conteos y dispersión temporal

| N | Dentro (ambos) | Fuera (ambos) | Semilla |
| --- | --- | --- | --- |
| 1000 | 773 | 227 | 42 |
| 10000 | 7798 | 2202 | 42 |
| 100000 | 78749 | 21251 | 42 |
| 1000000 | 785678 | 214322 | 42 |

| N | Mediana Python (ms) | DE Python (ms) | Mediana Java (ms) | DE Java (ms) |
| --- | --- | --- | --- | --- |
| 1000 | 0.422100 | 0.004934 | 0.005200 | 0.000100 |
| 10000 | 4.246800 | 0.019446 | 0.051400 | 0.000089 |
| 100000 | 42.204300 | 0.316199 | 0.518500 | 0.003419 |
| 1000000 | 416.618300 | 1.709618 | 5.160700 | 0.016660 |

La desviación estándar indica la variación temporal observada, no la incertidumbre de π. Los tiempos no permiten afirmar superioridad universal de un lenguaje: dependen del hardware, versiones, JIT, intérprete, sistema operativo y carga. Se comparó la misma lógica escalar; Java puede integrar llamadas y optimizar el bucle durante la compilación JIT, mientras Python realiza operaciones dinámicas por iteración. No se incluyó una implementación vectorizada de NumPy en la comparación principal.

### 6.3. Comparación de las secuencias

Los siguientes 20 valores se obtuvieron y exportaron separadamente. La igualdad indicada fue verificada automáticamente; diferencias de representación decimal en los archivos no implican diferencias del valor binario.

| Índice | Estado Python = Java | U Python = Java |
| --- | --- | --- |
| 1 | 1083814273 | 0.25234517478384078 |
| 2 | 378494188 | 0.088125045411288738 |
| 3 | 2479403867 | 0.57728119823150337 |
| 4 | 955863294 | 0.22255426598712802 |
| 5 | 1613448261 | 0.37566019711084664 |
| 6 | 110225632 | 0.025663904845714569 |
| 7 | 1921058495 | 0.44728128588758409 |
| 8 | 508781842 | 0.1184600037522614 |
| 9 | 3753001289 | 0.87381370575167239 |
| 10 | 4271921684 | 0.99463427532464266 |
| 11 | 3664477795 | 0.85320272366516292 |
| 12 | 2146095206 | 0.49967672815546393 |
| 13 | 2757373069 | 0.64200094644911587 |
| 14 | 3699926152 | 0.86145618744194508 |
| 15 | 2561818183 | 0.59646977647207677 |
| 16 | 389768954 | 0.090750156436115503 |
| 17 | 602196497 | 0.14020979800261557 |
| 18 | 4080598076 | 0.95008827652782202 |
| 19 | 3970935403 | 0.92455544578842819 |
| 20 | 3820240078 | 0.88946895627304912 |

### 6.4. Gráficos obtenidos

![Simulación de 10 000 puntos del mismo LCG](../resultados/graficos/simulacion_monte_carlo.png)

La visualización utiliza los 10 000 puntos completos del experimento correspondiente, con igual escala en ambos ejes. Se distinguen los puntos dentro y fuera y la frontera del cuarto de círculo.

![Convergencia de la estimación de pi](../resultados/graficos/convergencia_pi.png)

La estimación recorrió 3.092000 → 3.119200 → 3.149960 → 3.142712. La línea horizontal muestra la referencia π. La unión entre tamaños guía la lectura; no representa mediciones intermedias.

![Error absoluto de los experimentos](../resultados/graficos/error_absoluto.png)

El error observado disminuyó en los cuatro tamaños estudiados. La línea N⁻¹ᐟ² está anclada al primer error y solo ilustra una pendiente teórica; no es un ajuste estadístico ni una garantía para cada N.

![Comparación de tiempos de Python y Java](../resultados/graficos/comparacion_tiempos.png)

Las escalas logarítmicas permiten comparar el crecimiento temporal y las diferencias entre lenguajes sin ocultar los valores pequeños. Las mediciones individuales están disponibles para revisar la dispersión.

### 6.5. Experimento complementario con varias semillas

Se estudiaron las semillas 0, 1, 2, 3, 4, 5, 7, 42, 123 y 2026; cada N reinició el generador. Los archivos `experimento_semillas.csv` y `resumen_semillas.csv` contienen resultados reales. Se observaron **5 aumentos de error en 20 transiciones**, en las semillas [0, 5, 123, 2026]. Por ejemplo, con semilla 5 el error pasa de 0,001592654 a 0,001607346 y después a 0,004192654. Esto contradice una supuesta garantía de mejora en cada ejecución. Es un complemento descriptivo con diez trayectorias del mismo generador, no una prueba de independencia ni un estudio exhaustivo de calidad del LCG.

| N complementario | Error absoluto medio (10 semillas) | Error mediano | Aumentos respecto a N anterior |
| --- | --- | --- | --- |
| 1000 | 0.044000000 | 0.037592654 | 0 |
| 10000 | 0.020437061 | 0.021592654 | 4 |
| 100000 | 0.004556000 | 0.004200000 | 1 |

### 6.6. Ocho preguntas de análisis de la guía

**1. ¿Cómo cambia la estimación de π cuando aumenta el número de puntos?**

Para la semilla 42 se observaron 3.092000 → 3.119200 → 3.149960 → 3.142712. La mejor aproximación de esta ejecución corresponde a N=1000000. Los valores pueden oscilar por encima y por debajo de π porque la proporción de aciertos cambia al incorporar puntos.

**2. ¿Qué relación existe entre el tamaño de muestra y el error absoluto?**

Los errores reales fueron: N=1000: 0.049592654; N=10000: 0.022392654; N=100000: 0.008367346; N=1000000: 0.001119346. En esta trayectoria el error disminuyó en los cuatro tamaños estudiados. En el modelo ideal el error típico es O(1/√N), por lo que una muestra mayor mejora la precisión esperada, con fluctuaciones de una trayectoria a otra.

**3. ¿En cuál de los tamaños de muestra se obtuvo una mejor aproximación de π?**

En N=1000000, con π estimado=3.142712000 y error absoluto=0.001119346410. Esta conclusión surge de buscar el mínimo del CSV validado.

**4. ¿Qué lenguaje presentó menor tiempo de ejecución?**

Según las medias medidas: N=1000: Java; N=10000: Java; N=100000: Java; N=1000000: Java. La tabla principal y las medianas permiten comprobarlo. El resultado corresponde a estas implementaciones escalares y a este entorno.

**5. ¿Por qué los resultados obtenidos en Python y Java pueden ser diferentes?**

Pueden diferir por usar generadores distintos, semillas, orden de consumo, reinicios, criterios de frontera o conversiones diferentes. Incluso con la misma semilla, `random` de Python y `Random` de Java no aseguran la misma secuencia. Aquí se controlaron esas causas: estados, uniformes y conteos coincidieron y π/error cumplieron la tolerancia; la diferencia observada fue de tiempo por los mecanismos de ejecución de cada lenguaje.

**6. ¿Qué importancia tiene la generación de números pseudoaleatorios en el método Monte Carlo?**

Determina cómo se distribuyen los puntos y, por tanto, la fracción de aciertos. Una secuencia sesgada o con dependencias importantes puede deteriorar la aproximación. Un algoritmo explícito y una semilla documentada facilitan repetir y auditar el experimento. La coincidencia de 20 valores es una evidencia de implementación; no demuestra por sí sola la calidad estadística de toda la secuencia.

**7. ¿El aumento del número de puntos garantiza que cada ejecución obtenga un resultado más cercano al valor real?**

No. Mejora la precisión esperada bajo los supuestos del método, pero no garantiza descenso estrictamente monotónico del error de cada trayectoria. En los experimentos complementarios aparecieron 5 aumentos y la semilla 5 proporciona un contraejemplo directo.

**8. ¿Qué aplicaciones reales puede tener el método Monte Carlo en ingeniería, economía, informática y ciencias?**

En ingeniería permite propagar incertidumbre de parámetros y estimar confiabilidad; en economía, estudiar escenarios de inversión y riesgo; en informática, integrar iluminación en gráficos y evaluar algoritmos probabilísticos; en ciencias, estimar integrales multidimensionales y estudiar sistemas con muchas variables. Son aplicaciones conceptuales, no experimentos ejecutados en esta práctica. En cada caso deben definirse distribuciones y supuestos adecuados.

## 7. Preguntas de control

**1. ¿Qué es Monte Carlo?** Es una familia de métodos que aproxima cantidades mediante muestreo aleatorio o pseudoaleatorio y agregación de resultados. Aquí transforma la proporción de puntos dentro de un cuarto de círculo en una estimación de π.

**2. ¿Por qué el error disminuye al aumentar las muestras?** En el modelo de muestras independientes, la varianza del promedio se divide por N y su desviación típica disminuye como 1/√N. Esto describe la tendencia de precisión; el error absoluto de una ejecución concreta puede aumentar.

**3. ¿Qué relación existe entre precisión y costo computacional?** El trabajo crece aproximadamente de forma lineal con N y la precisión típica mejora de forma más lenta. Reducir el error típico por un factor k exige aproximadamente k² veces más puntos. Por ello se debe equilibrar exactitud y tiempo disponible.

**4. ¿Qué diferencias se observaron entre Python y Java?** Coincidieron secuencias, conteos, estimaciones y errores. Los tiempos fueron distintos: N=1000: Java; N=10000: Java; N=100000: Java; N=1000000: Java. Python facilitó el procesamiento de tablas y gráficos; Java ejecutó el mismo núcleo con optimización de la JVM y sin librerías externas.

**5. ¿En qué otros problemas puede utilizarse Monte Carlo?** Integración numérica, estimación de áreas y volúmenes, propagación de incertidumbre, confiabilidad, valoración por escenarios, gráficos por computador y simulación científica. El procedimiento se adapta a la cantidad que se busca estimar.

## 8. Conclusiones

1. Se implementaron y ejecutaron dos versiones modulares del experimento, con clasificación x²+y² ≤ 1 y exportaciones verificables para los cuatro tamaños exigidos.
2. La mejor aproximación observada fue 3.142712000, en N=1000000, con error absoluto 0.001119346410. Se distingue el valor aproximado del valor de referencia.
3. El tamaño de muestra influyó en la precisión: el error disminuyó en los cuatro tamaños estudiados. Los 5 aumentos del complemento demuestran que una muestra mayor no garantiza mejorar cada trayectoria.
4. La comparación de tiempos se realizó con 5 repeticiones después de 5 calentamientos. Los ganadores fueron N=1000: Java; N=10000: Java; N=100000: Java; N=1000000: Java. Es una observación local, condicionada por hardware, versiones y metodología.
5. Compartir el algoritmo LCG, sus parámetros y el orden de consumo permitió aislar la comparación computacional: coincidieron los 20 valores exportados y todos los conteos.
6. Monte Carlo ofrece una implementación sencilla, pero aumentar la precisión puede exigir un costo elevado: el trabajo crece como N y el error típico disminuye como N⁻¹ᐟ² bajo el modelo ideal.

## 9. Evidencias y demostración

Los archivos fuente están en `../python/` y `../java/src/`. Los CSV incluyen resultados agregados, las 5 mediciones por N y por lenguaje, los 20 valores iniciales y el complemento con diez semillas. Los archivos de entorno registran versiones y equipo. Los gráficos enlazados arriba son imágenes generadas a partir de esos datos, no capturas de pantalla.

Evidencia textual de las pruebas Python:

```text
test_estados_conocidos (__main__.PruebasGenerador.test_estados_conocidos) ... ok

test_intervalo_y_semillas_extremas (__main__.PruebasGenerador.test_intervalo_y_semillas_extremas) ... ok

test_normalizacion_exacta (__main__.PruebasGenerador.test_normalizacion_exacta) ... ok

test_reproducibilidad (__main__.PruebasGenerador.test_reproducibilidad) ... ok

test_semilla_invalida (__main__.PruebasGenerador.test_semilla_invalida) ... ok

test_semillas_distintas (__main__.PruebasGenerador.test_semillas_distintas) ... ok

test_conteo_invalido (__main__.PruebasMonteCarlo.test_conteo_invalido) ... ok

test_error_y_conteos (__main__.PruebasMonteCarlo.test_error_y_conteos) ... ok

test_exportacion_secuencia (__main__.PruebasMonteCarlo.test_exportacion_secuencia) ... ok

test_formula (__main__.PruebasMonteCarlo.test_formula) ... ok

test_n_invalido (__main__.PruebasMonteCarlo.test_n_invalido) ... ok

test_primer_punto_conocido (__main__.PruebasMonteCarlo.test_primer_punto_conocido) ... ok

test_simulacion_reproducible (__main__.PruebasMonteCarlo.test_simulacion_reproducible) ... ok

test_validacion_rechaza_csv_incompleto (__main__.PruebasMonteCarlo.test_validacion_rechaza_csv_incompleto) ... ok



----------------------------------------------------------------------

Ran 14 tests in 0.044s



OK
```

Evidencia textual de las comprobaciones Java:

```text
Pruebas Java: 17 comprobaciones correctas.
```

Evidencia adicional de cinco pruebas de integración: se ejecutó otra semilla por CLI en ambos lenguajes, con una ruta que contiene espacios; se verificaron rechazos de parámetros inválidos y se detectaron CSV alterados. Las alteraciones se realizaron en copias temporales, conservando los resultados de la entrega.

```text
test_rechaza_media_sin_respaldo (__main__.PruebasIntegracion.test_rechaza_media_sin_respaldo) ... ok

test_rechaza_secuencia_alterada (__main__.PruebasIntegracion.test_rechaza_secuencia_alterada) ... ok

test_rechaza_tamano_duplicado (__main__.PruebasIntegracion.test_rechaza_tamano_duplicado) ... ok

test_rechazo_parametros_cli (__main__.PruebasIntegracion.test_rechazo_parametros_cli) ... ok

test_semilla_alternativa_y_ruta_con_espacios (__main__.PruebasIntegracion.test_semilla_alternativa_y_ruta_con_espacios) ... ok



----------------------------------------------------------------------

Ran 5 tests in 9.568s



OK
```

Resumen real de la validación:

```text
VALIDACIÓN CRUZADA: CORRECTA
Semilla: 42; a=1664525; c=1013904223; m=4294967296.
Cuatro tamaños obligatorios presentes, únicos y ordenados.
20/20 estados enteros y 20/20 valores normalizados coinciden exactamente.
Secuencias contrastadas también contra el LCG de referencia en Python.
Conteos dentro y fuera idénticos para todos los tamaños y repeticiones.
Estimaciones de pi y errores iguales con tolerancia absoluta 1e-14 (relativa 0).
CSV de mediciones verificados: media, mediana, desviación y reproducibilidad.
Repeticiones por tamaño: 5; calentamientos previos: 5 de N=1000000.
Menor error: N=1000000, pi=3.142712000000, error=0.001119346410.
N=1000: menor tiempo promedio en Java; Python=0.420920 ms; Java=0.005200 ms.
N=10000: menor tiempo promedio en Java; Python=4.244740 ms; Java=0.051460 ms.
N=100000: menor tiempo promedio en Java; Python=42.336960 ms; Java=0.518320 ms.
N=1000000: menor tiempo promedio en Java; Python=417.302360 ms; Java=5.167460 ms.
Los tiempos corresponden a esta ejecución y dependen del hardware, versiones, JIT, carga y metodología.
```

La salida completa de los programas se conserva en [ejecución Python](../resultados/logs/ejecucion_python.txt), [ejecución Java](../resultados/logs/ejecucion_java.txt) y [validación cruzada](../resultados/validacion_cruzada.txt). Los scripts comprueban sus códigos de salida y se detienen ante fallos. `verificar_entrega.py` comprueba integridad del PDF, archivos, imágenes y enlaces de los Markdown. La ejecución completa se registra en `../resultados/logs/resumen_ejecucion.txt` cuando todas las etapas terminan correctamente.

El intento de ejecutar directamente `ejecutar_todo.ps1` fue rechazado porque la política local deshabilita scripts PowerShell. No se alteró esa política. Se añadió `ejecutar_todo.py` como ejecutor equivalente y se utiliza para probar todas las etapas de principio a fin; se verifica su código de salida y se conserva el registro final. Los scripts PowerShell y Bash se revisan mediante sus analizadores de sintaxis. No se afirma una ejecución nativa en Linux porque este equipo ejecuta Windows. La disponibilidad de Python/venv, JDK y acceso a paquetes es requisito para repetir el proyecto en otro equipo. El reporte final en Word se elaboró por separado sobre la plantilla institucional; la grabación del video queda pendiente de incorporar.

**Enlace del video de demostración: pendiente de incorporar por el estudiante después de grabarlo.**

Guion disponible en [guion del video](guion_video_demostracion.md), con duración sugerida de 5 a 8 minutos; la guía oficial no fija duración.

## 10. Bibliografía

Guamán, J. O. (2026). *Guía de Actividades Práctico-Experimentales Nro. 007: Estimación de resultados mediante el método de Monte Carlo*. Universidad Nacional de Loja, FEIRNNR, Carrera de Computación. [PDF oficial conservado](../ape_guia%20simulacion%20semana%207-signed.pdf). Documento de cuatro páginas, leído completamente, incluidas las preguntas, rúbrica y aprobación.

[2] “Diapositivas de la semana 6,” material de apoyo de la asignatura Simulación, Carrera de Computación, Universidad Nacional de Loja.
