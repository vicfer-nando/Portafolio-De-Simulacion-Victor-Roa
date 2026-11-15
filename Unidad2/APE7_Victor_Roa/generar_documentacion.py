"""Actualiza el informe y el README a partir de los resultados validados."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent
R = RAIZ / "resultados"


def tabla_md(encabezados, filas):
    return "\n".join(["| " + " | ".join(encabezados) + " |",
                      "| " + " | ".join(["---"] * len(encabezados)) + " |"]
                     + ["| " + " | ".join(map(str, fila)) + " |" for fila in filas])


def generar():
    validacion = (R / "validacion_cruzada.txt").read_text(encoding="utf-8")
    if not validacion.startswith("VALIDACIÓN CRUZADA: CORRECTA"):
        raise ValueError("Se requiere una validación cruzada correcta antes de documentar.")
    t = pd.read_csv(R / "comparacion_resultados.csv", float_precision="round_trip")
    py = pd.read_csv(R / "resultados_python.csv", float_precision="round_trip")
    ja = pd.read_csv(R / "resultados_java.csv", float_precision="round_trip")
    sec = pd.read_csv(R / "secuencia_python.csv", float_precision="round_trip")
    comp = pd.read_csv(R / "experimento_semillas.csv", float_precision="round_trip")
    rs = pd.read_csv(R / "resumen_semillas.csv", float_precision="round_trip")
    entorno = json.loads((R / "entorno_python.json").read_text(encoding="utf-8"))
    entorno_java = (R / "entorno_java.txt").read_text(encoding="utf-8")
    fecha = datetime.fromisoformat(entorno["fecha_utc"]).astimezone(timezone(timedelta(hours=-5)))
    mejor = t.loc[t.error_absoluto.idxmin()]
    semilla = int(t.semilla.iloc[0])
    nreps = int(py.repeticiones.iloc[0])
    nwarm = int(py.calentamientos.iloc[0])
    principal = tabla_md(["N", "π estimado", "Error absoluto", "Tiempo Python (ms)", "Tiempo Java (ms)"],
                         [(f"{int(f.N):,}".replace(",", " "), f"{f.pi_estimado:.9f}", f"{f.error_absoluto:.12f}",
                           f"{f.tiempo_python_ms:.6f}", f"{f.tiempo_java_ms:.6f}") for f in t.itertuples()])
    conteos = tabla_md(["N", "Dentro (ambos)", "Fuera (ambos)", "Semilla"],
                       [(int(f.N), int(f.dentro), int(f.fuera), int(f.semilla)) for f in t.itertuples()])
    secuencia = tabla_md(["Índice", "Estado Python = Java", "U Python = Java"],
                         [(int(f.indice), int(f.estado), f"{f.uniforme:.17g}") for f in sec.itertuples()])
    estadisticas = tabla_md(["N", "Mediana Python (ms)", "DE Python (ms)", "Mediana Java (ms)", "DE Java (ms)"],
                           [(int(p.n), f"{p.tiempo_mediana_ms:.6f}", f"{p.desviacion_ms:.6f}",
                             f"{j.tiempo_mediana_ms:.6f}", f"{j.desviacion_ms:.6f}") for p, j in zip(py.itertuples(), ja.itertuples())])
    semillas = tabla_md(["N complementario", "Error absoluto medio (10 semillas)", "Error mediano", "Aumentos respecto a N anterior"],
                        [(int(f.n), f"{f.error_medio:.9f}", f"{f.error_mediano:.9f}", int(f.aumentos_error)) for f in rs.itertuples()])
    aumentos = int(comp.aumento_error.sum())
    semillas_aumento = sorted(set(comp.loc[comp.aumento_error, "semilla"].tolist()))
    errores = "; ".join(f"N={int(f.N)}: {f.error_absoluto:.9f}" for f in t.itertuples())
    valores = " → ".join(f"{x:.6f}" for x in t.pi_estimado)
    ganadores = "; ".join(f"N={int(f.N)}: {f.mas_rapido}" for f in t.itertuples())
    trayectoria = "disminuyó en los cuatro tamaños estudiados" if (t.error_absoluto.diff().dropna() < 0).all() else "no disminuyó estrictamente en todos los aumentos de N"
    # Tee-Object de Windows PowerShell 5.1 puede escribir UTF-16.
    def log(nombre):
        datos = (R / "logs" / nombre).read_bytes()
        return datos.decode("utf-16") if datos.startswith((b"\xff\xfe", b"\xfe\xff")) else datos.decode("utf-8-sig")
    prueba_python = log("pruebas_python.txt")
    prueba_java = log("pruebas_java.txt")
    integracion = log("pruebas_integracion.txt")
    informe = rf'''# Actividad Práctico-Experimental Nro. 007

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
| Ejecución documentada | {fecha.strftime('%d/%m/%Y %H:%M:%S')} (America/Guayaquil, UTC−5) |

La guía oficial de cuatro páginas es la fuente principal. El resultado de aprendizaje R2 pide interpretar resultados de simulación con solidaridad, transparencia, responsabilidad y honestidad. Se documentan únicamente ejecuciones reales. La rúbrica menciona M/M/1, pero los objetivos y el procedimiento establecen la estimación de π por Monte Carlo; por coherencia se desarrolla esta última práctica.

## 2. Objetivos

**Objetivo general oficial:** aplicar el método de Monte Carlo para obtener aproximaciones numéricas mediante experimentos aleatorios.

1. Implementar un experimento Monte Carlo.
2. Analizar la influencia del tamaño de muestra sobre el error.
3. Comparar resultados obtenidos en Python y Java.

Como requisito de implementación cruzada, obtener dos programas funcionales que produzcan la misma secuencia al utilizar iguales parámetros.

## 3. Materiales y herramientas

Se utilizó un computador con **{entorno['procesador']}**, arquitectura {entorno['arquitectura']} y {entorno['procesadores_logicos']} procesadores lógicos. Sistema observado: `{entorno['sistema']}`. Se empleó la carpeta de trabajo abierta en Visual Studio Code; su CLI reportó la versión 1.146.0 durante esta preparación. La compilación y ejecución se realizaron desde terminal, sin depender del IDE.

Herramientas de cálculo realmente utilizadas: Python {entorno['python'].split()[0]}, NumPy {entorno['numpy']}, Pandas {entorno['pandas']} y Matplotlib {entorno['matplotlib']}; JDK/OpenJDK Temurin 17, con la versión exacta registrada a continuación. `unittest` y las bibliotecas estándar de Java se usaron para pruebas y exportación. NumPy se empleó para estadísticas y gráficos; no se vectorizó el núcleo de la comparación de tiempos. No se requieren dependencias externas de Java.

```text
{entorno_java.strip()}
```

Se creó un entorno virtual local. La primera instalación de dependencias falló por restricción de acceso a sockets; el reintento con acceso autorizado a la red completó la instalación dentro de `.venv`. No se modificaron configuraciones globales. La consulta CIM de CPU y memoria fue denegada; se obtuvo el modelo del procesador mediante una lectura del registro y la información portable de Python/Java. No se afirma una cantidad de RAM no verificada.

## 4. Fundamento teórico

### 4.1. Monte Carlo y números pseudoaleatorios

Monte Carlo aproxima cantidades numéricas a partir de muestras y promedios. En un computador se utilizan secuencias deterministas pseudoaleatorias: una semilla permite repetir exactamente el experimento. La calidad de la distribución y las dependencias entre valores influyen en la validez de la aproximación.

Se implementó el generador congruencial lineal (LCG):

$$X_{{n+1}}=(1664525X_n+1013904223)\bmod 4294967296,\qquad U_n=X_n/4294967296.$$

La semilla de esta ejecución es **{semilla}** (valor predeterminado: 42). Los estados satisfacen 0 ≤ X < 2³² y los valores normalizados pertenecen a [0,1). Cada punto consume dos valores consecutivos: x=U₂ᵢ₋₁, y=U₂ᵢ. El primer valor exportado corresponde a X₁, después de actualizar X₀. Se reinicia el generador en cada tamaño y en cada repetición.

El LCG es adecuado para esta comparación didáctica y no es criptográficamente seguro. Su periodo finito y estructura pueden producir dependencias; la coincidencia de secuencias demuestra reproducibilidad, pero no certifica independencia estadística. En Java se emplea `long`: el máximo producto más incremento es menor que 7,15×10¹⁵, muy por debajo de 2⁶³−1. La conversión X/2³² es representable exactamente en `double`, porque X tiene a lo sumo 32 bits significativos. Ambos lenguajes usan aritmética binaria de doble precisión para las coordenadas y la estimación.

### 4.2. Fundamento geométrico y probabilístico

El cuadrado [0,1)×[0,1) tiene área 1. El cuarto de círculo de radio 1 en ese cuadrado tiene área π/4. Si los puntos son uniformes e idealmente independientes, la probabilidad de cumplir x²+y² ≤ 1 es p=π/4. La fracción observada Nc/N estima esa probabilidad, por lo que:

$$\widehat{{\pi}}=4\frac{{N_c}}{{N}},\qquad E_{{abs}}=|\pi-\widehat{{\pi}}|.$$

Se utilizan `math.pi` y `Math.PI` como referencias numéricas de doble precisión. Incluir la frontera mediante ≤ no modifica el área en el modelo continuo.

### 4.3. Tamaño de muestra, error y costo

Para indicadores independientes de pertenencia, Var(Nc/N)=p(1−p)/N y el error estándar de π estimado es 4√(p(1−p)/N). El orden típico es O(1/√N), bajo los supuestos de muestreo adecuados. Se trata de precisión esperada, no de una cota exacta para el error observado del LCG. Para reducir aproximadamente a la mitad el error típico hacen falta cuatro veces más puntos. El núcleo tiene costo temporal O(N) y memoria auxiliar O(1); la visualización almacena solamente 10 000 puntos. Una trayectoria puede presentar aumentos locales del error.

## 5. Procedimiento y metodología

1. Se leyó completamente la guía, se conservó el PDF original y se comprobó la disponibilidad de Python, Java y javac. La bibliografía de la guía también remite a las diapositivas de la semana 6.
2. Se separaron los módulos Python, las clases Java, los resultados y los documentos en subcarpetas de la raíz existente, evitando duplicar el proyecto en una carpeta adicional.
3. Se implementó el mismo LCG con a=1664525, c=1013904223 y m=4294967296. Las semillas válidas son enteros de 0 a 4294967295.
4. Python y Java generan dos coordenadas por punto y contabilizan la condición x²+y² ≤ 1. Se validan tamaños positivos; Python restringe N al mismo rango entero admitido por Java.
5. Se ejecutaron pruebas de estados conocidos, rango, reproducibilidad, entradas inválidas, fórmulas, conteos y exportaciones. Se compiló Java con `javac -encoding UTF-8 -d java/bin java/src/*.java`.
6. En cada proceso se realizaron **{nwarm} calentamientos con N=1 000 000** antes de medir los cuatro tamaños. Esto permite que la JVM compile y optimice rutas frecuentes. No constituye una demostración de estabilización completa del JIT.
7. Para cada N se midieron **{nreps} repeticiones**, siempre reiniciando la semilla. Se usó `time.perf_counter()` en Python y `System.nanoTime()` en Java. Se midió la inicialización local del generador, la generación de puntos, la clasificación y la estimación. La validación de entradas se hace antes; el constructor repite una comprobación constante de semilla en ambos lenguajes. El cálculo del error, los objetos de resultado, E/S, gráficos, calentamientos, compilación e inicio de procesos quedan fuera del intervalo.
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
for (int i = 0; i < n; i++) {{
    double x = generador.uniforme();
    double y = generador.uniforme();
    if (x * x + y * y <= 1.0) dentro++;
}}
double piEstimado = 4.0 * (dentro / (double) n);
```

## 6. Resultados y análisis

### 6.1. Tabla principal solicitada por la guía

Los valores de π y error son comunes después de verificar la coincidencia de ambos lenguajes. Los tiempos son **promedios de {nreps} mediciones reales**, en milisegundos; los CSV conservan más cifras que esta presentación.

{principal}

### 6.2. Conteos y dispersión temporal

{conteos}

{estadisticas}

La desviación estándar indica la variación temporal observada, no la incertidumbre de π. Los tiempos no permiten afirmar superioridad universal de un lenguaje: dependen del hardware, versiones, JIT, intérprete, sistema operativo y carga. Se comparó la misma lógica escalar; Java puede integrar llamadas y optimizar el bucle durante la compilación JIT, mientras Python realiza operaciones dinámicas por iteración. No se incluyó una implementación vectorizada de NumPy en la comparación principal.

### 6.3. Comparación de las secuencias

Los siguientes 20 valores se obtuvieron y exportaron separadamente. La igualdad indicada fue verificada automáticamente; diferencias de representación decimal en los archivos no implican diferencias del valor binario.

{secuencia}

### 6.4. Gráficos obtenidos

![Simulación de 10 000 puntos del mismo LCG](../resultados/graficos/simulacion_monte_carlo.png)

La visualización utiliza los 10 000 puntos completos del experimento correspondiente, con igual escala en ambos ejes. Se distinguen los puntos dentro y fuera y la frontera del cuarto de círculo.

![Convergencia de la estimación de pi](../resultados/graficos/convergencia_pi.png)

La estimación recorrió {valores}. La línea horizontal muestra la referencia π. La unión entre tamaños guía la lectura; no representa mediciones intermedias.

![Error absoluto de los experimentos](../resultados/graficos/error_absoluto.png)

El error observado {trayectoria}. La línea N⁻¹ᐟ² está anclada al primer error y solo ilustra una pendiente teórica; no es un ajuste estadístico ni una garantía para cada N.

![Comparación de tiempos de Python y Java](../resultados/graficos/comparacion_tiempos.png)

Las escalas logarítmicas permiten comparar el crecimiento temporal y las diferencias entre lenguajes sin ocultar los valores pequeños. Las mediciones individuales están disponibles para revisar la dispersión.

### 6.5. Experimento complementario con varias semillas

Se estudiaron las semillas 0, 1, 2, 3, 4, 5, 7, 42, 123 y 2026; cada N reinició el generador. Los archivos `experimento_semillas.csv` y `resumen_semillas.csv` contienen resultados reales. Se observaron **{aumentos} aumentos de error en 20 transiciones**, en las semillas {semillas_aumento}. Por ejemplo, con semilla 5 el error pasa de 0,001592654 a 0,001607346 y después a 0,004192654. Esto contradice una supuesta garantía de mejora en cada ejecución. Es un complemento descriptivo con diez trayectorias del mismo generador, no una prueba de independencia ni un estudio exhaustivo de calidad del LCG.

{semillas}

### 6.6. Ocho preguntas de análisis de la guía

**1. ¿Cómo cambia la estimación de π cuando aumenta el número de puntos?**

Para la semilla {semilla} se observaron {valores}. La mejor aproximación de esta ejecución corresponde a N={int(mejor.N)}. Los valores pueden oscilar por encima y por debajo de π porque la proporción de aciertos cambia al incorporar puntos.

**2. ¿Qué relación existe entre el tamaño de muestra y el error absoluto?**

Los errores reales fueron: {errores}. En esta trayectoria el error {trayectoria}. En el modelo ideal el error típico es O(1/√N), por lo que una muestra mayor mejora la precisión esperada, con fluctuaciones de una trayectoria a otra.

**3. ¿En cuál de los tamaños de muestra se obtuvo una mejor aproximación de π?**

En N={int(mejor.N)}, con π estimado={mejor.pi_estimado:.9f} y error absoluto={mejor.error_absoluto:.12f}. Esta conclusión surge de buscar el mínimo del CSV validado.

**4. ¿Qué lenguaje presentó menor tiempo de ejecución?**

Según las medias medidas: {ganadores}. La tabla principal y las medianas permiten comprobarlo. El resultado corresponde a estas implementaciones escalares y a este entorno.

**5. ¿Por qué los resultados obtenidos en Python y Java pueden ser diferentes?**

Pueden diferir por usar generadores distintos, semillas, orden de consumo, reinicios, criterios de frontera o conversiones diferentes. Incluso con la misma semilla, `random` de Python y `Random` de Java no aseguran la misma secuencia. Aquí se controlaron esas causas: estados, uniformes y conteos coincidieron y π/error cumplieron la tolerancia; la diferencia observada fue de tiempo por los mecanismos de ejecución de cada lenguaje.

**6. ¿Qué importancia tiene la generación de números pseudoaleatorios en el método Monte Carlo?**

Determina cómo se distribuyen los puntos y, por tanto, la fracción de aciertos. Una secuencia sesgada o con dependencias importantes puede deteriorar la aproximación. Un algoritmo explícito y una semilla documentada facilitan repetir y auditar el experimento. La coincidencia de 20 valores es una evidencia de implementación; no demuestra por sí sola la calidad estadística de toda la secuencia.

**7. ¿El aumento del número de puntos garantiza que cada ejecución obtenga un resultado más cercano al valor real?**

No. Mejora la precisión esperada bajo los supuestos del método, pero no garantiza descenso estrictamente monotónico del error de cada trayectoria. En los experimentos complementarios aparecieron {aumentos} aumentos y la semilla 5 proporciona un contraejemplo directo.

**8. ¿Qué aplicaciones reales puede tener el método Monte Carlo en ingeniería, economía, informática y ciencias?**

En ingeniería permite propagar incertidumbre de parámetros y estimar confiabilidad; en economía, estudiar escenarios de inversión y riesgo; en informática, integrar iluminación en gráficos y evaluar algoritmos probabilísticos; en ciencias, estimar integrales multidimensionales y estudiar sistemas con muchas variables. Son aplicaciones conceptuales, no experimentos ejecutados en esta práctica. En cada caso deben definirse distribuciones y supuestos adecuados.

## 7. Preguntas de control

**1. ¿Qué es Monte Carlo?** Es una familia de métodos que aproxima cantidades mediante muestreo aleatorio o pseudoaleatorio y agregación de resultados. Aquí transforma la proporción de puntos dentro de un cuarto de círculo en una estimación de π.

**2. ¿Por qué el error disminuye al aumentar las muestras?** En el modelo de muestras independientes, la varianza del promedio se divide por N y su desviación típica disminuye como 1/√N. Esto describe la tendencia de precisión; el error absoluto de una ejecución concreta puede aumentar.

**3. ¿Qué relación existe entre precisión y costo computacional?** El trabajo crece aproximadamente de forma lineal con N y la precisión típica mejora de forma más lenta. Reducir el error típico por un factor k exige aproximadamente k² veces más puntos. Por ello se debe equilibrar exactitud y tiempo disponible.

**4. ¿Qué diferencias se observaron entre Python y Java?** Coincidieron secuencias, conteos, estimaciones y errores. Los tiempos fueron distintos: {ganadores}. Python facilitó el procesamiento de tablas y gráficos; Java ejecutó el mismo núcleo con optimización de la JVM y sin librerías externas.

**5. ¿En qué otros problemas puede utilizarse Monte Carlo?** Integración numérica, estimación de áreas y volúmenes, propagación de incertidumbre, confiabilidad, valoración por escenarios, gráficos por computador y simulación científica. El procedimiento se adapta a la cantidad que se busca estimar.

## 8. Conclusiones

1. Se implementaron y ejecutaron dos versiones modulares del experimento, con clasificación x²+y² ≤ 1 y exportaciones verificables para los cuatro tamaños exigidos.
2. La mejor aproximación observada fue {mejor.pi_estimado:.9f}, en N={int(mejor.N)}, con error absoluto {mejor.error_absoluto:.12f}. Se distingue el valor aproximado del valor de referencia.
3. El tamaño de muestra influyó en la precisión: el error {trayectoria}. Los {aumentos} aumentos del complemento demuestran que una muestra mayor no garantiza mejorar cada trayectoria.
4. La comparación de tiempos se realizó con {nreps} repeticiones después de {nwarm} calentamientos. Los ganadores fueron {ganadores}. Es una observación local, condicionada por hardware, versiones y metodología.
5. Compartir el algoritmo LCG, sus parámetros y el orden de consumo permitió aislar la comparación computacional: coincidieron los 20 valores exportados y todos los conteos.
6. Monte Carlo ofrece una implementación sencilla, pero aumentar la precisión puede exigir un costo elevado: el trabajo crece como N y el error típico disminuye como N⁻¹ᐟ² bajo el modelo ideal.

## 9. Evidencias y demostración

Los archivos fuente están en `../python/` y `../java/src/`. Los CSV incluyen resultados agregados, las {nreps} mediciones por N y por lenguaje, los 20 valores iniciales y el complemento con diez semillas. Los archivos de entorno registran versiones y equipo. Los gráficos enlazados arriba son imágenes generadas a partir de esos datos, no capturas de pantalla.

Evidencia textual de las pruebas Python:

```text
{prueba_python.strip()}
```

Evidencia textual de las comprobaciones Java:

```text
{prueba_java.strip()}
```

Evidencia adicional de cinco pruebas de integración: se ejecutó otra semilla por CLI en ambos lenguajes, con una ruta que contiene espacios; se verificaron rechazos de parámetros inválidos y se detectaron CSV alterados. Las alteraciones se realizaron en copias temporales, conservando los resultados de la entrega.

```text
{integracion.strip()}
```

Resumen real de la validación:

```text
{validacion.strip()}
```

La salida completa de los programas se conserva en [ejecución Python](../resultados/logs/ejecucion_python.txt), [ejecución Java](../resultados/logs/ejecucion_java.txt) y [validación cruzada](../resultados/validacion_cruzada.txt). Los scripts comprueban sus códigos de salida y se detienen ante fallos. `verificar_entrega.py` comprueba integridad del PDF, archivos, imágenes y enlaces de los Markdown. La ejecución completa se registra en `../resultados/logs/resumen_ejecucion.txt` cuando todas las etapas terminan correctamente.

El intento de ejecutar directamente `ejecutar_todo.ps1` fue rechazado porque la política local deshabilita scripts PowerShell. No se alteró esa política. Se añadió `ejecutar_todo.py` como ejecutor equivalente y se utiliza para probar todas las etapas de principio a fin; se verifica su código de salida y se conserva el registro final. Los scripts PowerShell y Bash se revisan mediante sus analizadores de sintaxis. No se afirma una ejecución nativa en Linux porque este equipo ejecuta Windows. La disponibilidad de Python/venv, JDK y acceso a paquetes es requisito para repetir el proyecto en otro equipo. El reporte final en Word se elaboró por separado sobre la plantilla institucional; la grabación del video queda pendiente de incorporar.

**Enlace del video de demostración: pendiente de incorporar por el estudiante después de grabarlo.**

Guion disponible en [guion del video](guion_video_demostracion.md), con duración sugerida de 5 a 8 minutos; la guía oficial no fija duración.

## 10. Bibliografía

Guamán, J. O. (2026). *Guía de Actividades Práctico-Experimentales Nro. 007: Estimación de resultados mediante el método de Monte Carlo*. Universidad Nacional de Loja, FEIRNNR, Carrera de Computación. [PDF oficial conservado](../ape_guia%20simulacion%20semana%207-signed.pdf). Documento de cuatro páginas, leído completamente, incluidas las preguntas, rúbrica y aprobación.

[2] “Diapositivas de la semana 6,” material de apoyo de la asignatura Simulación, Carrera de Computación, Universidad Nacional de Loja.
'''
    (RAIZ / "documentos").mkdir(exist_ok=True)
    (RAIZ / "documentos/informe_resultados.md").write_text(informe, encoding="utf-8")
    readme = f'''# APE 7 · Estimación de π mediante Monte Carlo

Práctica de Simulación de Sistemas, Universidad Nacional de Loja. Estudiante: **Victor Fernando Roa Carrión**, quinto ciclo. Docente: José O. Guamán Q. Se implementa el mismo LCG y el mismo algoritmo escalar en Python y Java para analizar precisión, tiempo y reproducibilidad.

## Objetivos y estructura

Implementar Monte Carlo, analizar el error al variar N y comparar resultados y tiempos de Python y Java. Se utiliza la carpeta actual como raíz del proyecto y se conserva el PDF original.

```text
python/                       LCG, simulación, gráficos, 14 pruebas y 5 de integración
java/src/                     Generador, MonteCarlo, Resultado, Main y Pruebas
resultados/                   CSV, entornos, validación, mediciones y complemento
resultados/graficos/           Cuatro imágenes PNG a 200 ppp
resultados/logs/               Evidencias textuales de las etapas
documentos/                   Informe y guion del video
comparar_resultados.py        Validación cruzada y consolidación
generar_documentacion.py      Informe/README basados en los CSV validados
verificar_entrega.py          Integridad y comprobación final de artefactos
ejecutar_todo.ps1 / .sh        Automatización para Windows y Linux
ejecutar_todo.py               Alternativa portable sin ejecutar archivos PowerShell
```

## Requisitos

Python 3.12 o posterior con `venv` y `pip` (NumPy fijado requiere ≥3.12); JDK 17 o posterior (`java` y `javac` en PATH); PowerShell en Windows o Bash en Linux. Acceso al índice de paquetes o a una caché compatible para la instalación inicial. Dependencias Python fijadas en `python/requirements.txt`. No hay dependencias externas de Java. `.venv` (Windows) y `.venv-linux` (Linux) se crean localmente sin activación ni cambios de seguridad.

Entorno de los resultados actuales: Python {entorno['python'].split()[0]}, NumPy {entorno['numpy']}, Pandas {entorno['pandas']}, Matplotlib {entorno['matplotlib']}; Temurin/OpenJDK 17.0.20.1; {entorno['procesador']}, {entorno['procesadores_logicos']} procesadores lógicos, Windows 11. Detalles en `resultados/entorno_python.json` y `resultados/entorno_java.txt`.

## Ejecución completa

Desde PowerShell, en la raíz:

```powershell
# Funciona en este equipo sin modificar la política de PowerShell:
python ejecutar_todo.py
# Parámetros opcionales:
python ejecutar_todo.py --semilla 7 --repeticiones 5 --calentamientos 5
# Script solicitado, para equipos cuya política permita ejecutar .ps1:
.\\ejecutar_todo.ps1
# Semilla opcional; ambos programas recibirán el mismo valor:
.\\ejecutar_todo.ps1 -Semilla 7 -Repeticiones 5 -Calentamientos 5
```

Desde Bash en Linux:

```bash
bash ejecutar_todo.sh
# Parámetros opcionales: semilla, repeticiones y calentamientos
bash ejecutar_todo.sh 7 5 5
```

Los scripts verifican herramientas, crean el entorno local, instalan dependencias, ejecutan pruebas y simulaciones, compilan Java, validan CSV, generan gráficos y actualizan el informe/README. Se detienen si una etapa falla. Las rutas admiten espacios. Los tiempos cambian entre ejecuciones y los resultados se sobrescriben deliberadamente. El complemento de diez semillas conserva su conjunto fijo de semillas. La política local bloqueó el intento de ejecutar `.ps1`; se conservó la configuración y se ejecuta la alternativa Python de principio a fin. PowerShell y Bash se verifican sintácticamente; no se afirma ejecución nativa en Linux. En Linux también se puede usar `python3 ejecutar_todo.py`.

## Comandos individuales (PowerShell)

```powershell
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r python/requirements.txt
.\\.venv\\Scripts\\python.exe python/test_monte_carlo.py
.\\.venv\\Scripts\\python.exe python/main.py --semilla 42
javac -encoding UTF-8 -d java/bin java/src/*.java
java -cp java/bin Pruebas
java -cp java/bin Main --semilla 42
.\\.venv\\Scripts\\python.exe comparar_resultados.py
.\\.venv\\Scripts\\python.exe python/test_integracion.py
.\\.venv\\Scripts\\python.exe python/graficos.py
.\\.venv\\Scripts\\python.exe python/experimento_semillas.py
.\\.venv\\Scripts\\python.exe generar_documentacion.py
.\\.venv\\Scripts\\python.exe verificar_entrega.py
```

Para comandos individuales en Linux: `python3 -m venv .venv-linux` y utilizar `.venv-linux/bin/python` en los mismos comandos Python. Crear previamente `java/bin` con `mkdir -p java/bin`; los comandos `javac` y `java` son iguales. No hace falta activar el entorno. No se debe comparar un archivo de una semilla con otro de una semilla diferente; la validación lo rechaza.

## Algoritmo y parámetros

`X(n+1) = (1664525*X(n) + 1013904223) mod 4294967296`; `U=X/4294967296`. Semilla predeterminada: 42; válida entre 0 y 4294967295. Cada punto consume dos U consecutivos y se acepta si `x*x+y*y <= 1`. Se reinicia la semilla para cada tamaño y repetición. `π estimado = 4*(dentro/N)`; error absoluto respecto de `math.pi`/`Math.PI`. En Java se usan estados `long`.

## Resultados reales actuales

Ejecución: {fecha.strftime('%d/%m/%Y %H:%M:%S')} (Guayaquil), semilla {semilla}. Medias de {nreps} repeticiones después de {nwarm} calentamientos con un millón de puntos; solo se mide el núcleo, sin E/S, gráficos, compilación ni arranque.

{principal}

Menor error: N={int(mejor.N)}, π≈{mejor.pi_estimado:.9f}. Tiempos condicionados por equipo, versiones, optimizaciones y metodología. La comparación utiliza bucles escalares, sin vectorización de NumPy. Los CSV incluyen medianas, desviaciones y mediciones individuales. El complemento con diez semillas produjo {aumentos} aumentos del error entre tamaños consecutivos: aumentar N mejora la precisión esperada, pero no garantiza mejora estricta en cada trayectoria.

## Validación, gráficos y documentos

`comparar_resultados.py` exige los cuatro tamaños, parámetros y semillas iguales, cinco o más repeticiones/calentamientos, 20 estados y uniformes coincidentes, conteos idénticos y fórmulas correctas. Verifica además media, mediana y desviación contra las mediciones individuales. Tolerancia absoluta de π/error: 1e-14; uniformes y estados: igualdad exacta. Si falla, devuelve código 1 y elimina la consolidación anterior. Resumen: [validación cruzada](resultados/validacion_cruzada.txt); tabla completa: [CSV comparativo](resultados/comparacion_resultados.csv).

Gráficos en `resultados/graficos/`: [simulación](resultados/graficos/simulacion_monte_carlo.png), [convergencia](resultados/graficos/convergencia_pi.png), [error](resultados/graficos/error_absoluto.png) y [tiempos](resultados/graficos/comparacion_tiempos.png).

Entrega académica: [informe completo](documentos/informe_resultados.md) y [guion de demostración](documentos/guion_video_demostracion.md). El informe responde las ocho preguntas de análisis y las cinco de control. Solo queda incorporar el enlace del video que grabará el estudiante. La guía contiene una referencia inconsistente a M/M/1 en la rúbrica; el proyecto desarrolla la estimación de π indicada por sus objetivos y procedimiento. El reporte final en Word se elaboró por separado sobre la plantilla institucional. La bibliografía de la guía oficial también remite a las diapositivas de la semana 6.
'''
    (RAIZ / "README.md").write_text(readme, encoding="utf-8")
    print("Informe y README actualizados a partir de los CSV validados.")


if __name__ == "__main__":
    generar()
