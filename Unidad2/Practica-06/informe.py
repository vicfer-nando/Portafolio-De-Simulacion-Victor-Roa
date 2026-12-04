"""Redacta el informe a partir de resultados previamente validados."""

import platform

import matplotlib
import numpy
import scipy


def escribir_informe(ruta, detalles, tabla, tabla_md):
    estadisticas = ["| Configuración | Lenguaje | χ² (gl=9) | p χ² | D+ | D− | D | p KS |",
                    "|---|---|---:|---:|---:|---:|---:|---:|"]
    parametros = []
    frecuencias = []
    decisiones = []
    for detalle in detalles:
        nombre, meta = detalle["nombre"], detalle["parametros"]
        parametros.append(f"| {nombre} | {meta['semilla']} | {meta['a']} | {meta['c']} | {meta['m']} | {meta['n']} |")
        frecuencias.append(f"- **{nombre}:** {detalle['observadas']}; esperada en cada intervalo: {int(meta['n']) / 10:g}.")
        r = detalle["python"]
        decisiones.append(f"- **{nombre}:** Chi-cuadrado: {r['decision_chi']}; KS: {r['decision_ks']}.")
        for lenguaje in ("python", "java"):
            r = detalle[lenguaje]
            estadisticas.append(f"| {nombre} | {lenguaje.capitalize()} | {float(r['chi2']):.10g} | "
                                f"{float(r['p_chi']):.12g} | {float(r['d_mas']):.12g} | "
                                f"{float(r['d_menos']):.12g} | {float(r['ks']):.12g} | {float(r['p_ks']):.12g} |")
    principal = detalles[0]["python"]
    rechaza_principal = principal["decision_chi"] == "se rechaza H0" or principal["decision_ks"] == "se rechaza H0"
    analisis_principal = (
        "La configuración principal es rechazada por al menos una prueba; los datos aportan evidencia contra la uniformidad al 5%."
        if rechaza_principal else
        "La configuración principal no es rechazada por ninguna de las dos pruebas al 5%; la muestra es compatible con la uniformidad según estos contrastes. Esto no prueba H0.")
    gana_java = sum(f["tiempo_java_s"] < f["tiempo_python_s"] for f in tabla)
    diferencias = max(d["diferencia_p_ks"] for d in detalles)
    texto = f"""# Informe de resultados — APE N.º 006

Asignatura: Simulación. Guía de práctica del 5 y 6 de noviembre de 2026.

## 1. Objetivo y alcance

Evaluar la uniformidad de secuencias LCG mediante Chi-cuadrado y Kolmogorov-Smirnov, interpretar estadísticos y valores p, comparar configuraciones y comprobar implementaciones reproducibles en Python y Java.

Se leyeron las siete páginas de `ape_guia simulacion semana 6.pdf` y se revisaron visualmente las fórmulas de la página 3. La sección 8 solo indica «Práctica necesaria para las siguientes»: no contiene rúbrica ni puntajes. La página 7 contiene la aprobación, sin actividades adicionales. No se inventan criterios de evaluación.

## 2. Implementaciones y decisiones

Python separa generación, contrastes, Monte Carlo, gráficos y ejecución; Java separa esas responsabilidades y la exportación CSV. Las bibliotecas calculan los valores p; los estadísticos χ², D+ y D− se calculan explícitamente. Los resultados de este documento provienen de los CSV validados por `comparar_resultados.py`.

La semilla X₀ inicia el estado interno; el primer dato exportado es X₁. Se usa Xₙ₊₁=(aXₙ+c) mod m y Uₙ₊₁=Xₙ₊₁/m. Los intervalos de Chi-cuadrado son [i/10,(i+1)/10), i=0,…,9; U pertenece a [0,1). Se exige N≥50 para mantener frecuencias esperadas de al menos 5. El módulo se limita a 2⁵³ y se comprueba a(m−1)+c≤2⁶³−1 en ambos lenguajes. Para los parámetros iniciales ese máximo es 7 149 081 450 614 098, seguro en `long`.

La sección 6 pide π pero no explica su algoritmo: se adopta Monte Carlo en el cuadrado [0,1)². N significa **puntos**, por lo que se consumen 2N estados. Cada tamaño y repetición reinicia la misma semilla. Se cuenta x²+y²≤1 y se estima π=4·dentro/N. Este experimento es independiente de los contrastes.

## 3. Parámetros utilizados

| Configuración | Semilla | a | c | m | N estadístico |
|---|---:|---:|---:|---:|---:|
{chr(10).join(parametros)}

La configuración **deficiente** es un caso de prueba deliberado: a=1 y c=0 mantienen el estado 1, con período 1 y U=0,0625 constante. Permite comprobar que las pruebas detectan un fallo claro. No es una propuesta de generador útil. La configuración inicial principal tiene incremento impar y a−1 divisible por 4; para m=2³² cumple las condiciones de período completo del LCG mixto, lo cual tampoco garantiza independencia ni calidad en dimensiones superiores.

## 4. Hipótesis, estadísticos y resultados

H0: los valores siguen U(0,1). H1: no siguen U(0,1). Se usa α=0,05. Con p≥0,05 no se rechaza H0; con p<0,05 se rechaza. La calibración habitual de los valores p supone observaciones independientes de una distribución continua bajo H0: en un LCG determinista y discretizado, estos valores se interpretan como diagnósticos nominales de uniformidad.

Chi-cuadrado: χ²=Σ(Oᵢ−Eᵢ)²/Eᵢ, Eᵢ=N/10 y gl=9. KS: D+=max(i/N−u₍ᵢ₎), D−=max(u₍ᵢ₎−(i−1)/N), D=max(D+,D−). Se consideran los dos límites de cada salto empírico, incluidos empates.

{chr(10).join(estadisticas)}

{chr(10).join(decisiones)}

Frecuencias observadas, en el orden de los diez intervalos:

{chr(10).join(frecuencias)}

SciPy usa `chi2.sf` y `kstwo.sf`. Java usa la gamma regularizada superior para χ² y la CDF KS de tamaño finito de Commons Math, con aproximación Pelz-Good para N grande. Se tolera una diferencia absoluta ≤10⁻⁷ en p KS por los distintos algoritmos numéricos; la mayor diferencia observada es {diferencias:.6g}. Para estadísticos se usa 10⁻¹² y para p χ², 10⁻¹⁰. Los estados y los valores normalizados coinciden exactamente como enteros y `double`/`float` binario64, aunque el texto decimal del CSV pueda tener distinto formato.

Un p exportado como 0 representa una cola numéricamente despreciable, no una probabilidad matemática exactamente nula. Java comprueba la cota de Dvoretzky–Kiefer–Wolfowitz, p≤2exp(−2ND²), para devolver 0 cuando incluso esa cota está por debajo del mínimo `double`; así evita residuos espurios de Pelz-Good en el caso constante. En otras colas pequeñas, la resta 1−CDF en Java puede perder precisión relativa: las comparaciones usan tolerancia absoluta y comprueban también la decisión. No se afirma que los valores p de ambas bibliotecas sean idénticos.

Las gráficas `resultados/graficos/ecdf_principal.png` y `ecdf_deficiente.png` muestran la ECDF escalonada y F(x)=x; los valores repetidos se agrupan en un único salto.

![Distribución acumulada de la configuración principal](resultados/graficos/ecdf_principal.png)

![Distribución acumulada de la configuración deficiente](resultados/graficos/ecdf_deficiente.png)

## 5. Estimación de π y rendimiento

{tabla_md}

Cada tiempo es la **mediana de cinco ejecuciones**, en segundos, después de tres calentamientos de 1 000 000 de puntos por lenguaje. Se mide exclusivamente generación y cálculo Monte Carlo con `time.perf_counter()` y `System.nanoTime()`. La compilación, el arranque de JVM, los CSV, los gráficos y la consola quedan fuera del intervalo. Las 20 mediciones individuales por lenguaje se conservan en `mediciones.csv`. Se ejecutan los benchmarks de los lenguajes consecutivamente; no se mide su ejecución simultánea.

Java obtuvo menor mediana en {gana_java} de los 4 tamaños medidos. Esta observación corresponde al equipo y ejecución registrados; no demuestra superioridad universal. El error de π es absoluto respecto de la constante π de cada lenguaje y no tiene por qué disminuir de forma monótona al aumentar N.

Entorno Python: {platform.python_version()}, {platform.system()} {platform.release()}, {platform.machine()}; NumPy {numpy.__version__}, Matplotlib {matplotlib.__version__}, SciPy {scipy.__version__}. La versión efectiva de Java se conserva en `resultados/entorno_java.txt` al ejecutar el flujo completo. Biblioteca Java: Apache Commons Math 3.6.1. Pandas no se añade porque el módulo estándar `csv` cubre esta práctica.

## 6. Análisis y conclusiones

{analisis_principal}

El generador constante concentra todos los datos en el primer intervalo y produce una desviación acumulada muy grande; ambos contrastes rechazan su uniformidad. La coincidencia entre lenguajes verifica que se comparó el mismo experimento, con los mismos estados y pares Monte Carlo. La estimación de π compara rendimiento de ese cálculo, no el tiempo de las pruebas estadísticas.

Superar estos contrastes **no demuestra independencia estadística completa ni aleatoriedad verdadera**. Ambos examinan el ajuste marginal a una uniforme; pueden pasar por alto correlaciones seriales, períodos y estructuras multidimensionales. La secuencia LCG sigue siendo determinista y reproducible. Para aplicaciones exigentes harían falta más diagnósticos y una elección fundamentada del generador.

## 7. Preguntas de control

1. **¿Qué es la hipótesis nula?** Es la afirmación de referencia que se somete a contraste. Aquí establece que la distribución de los valores es uniforme U(0,1), bajo los supuestos del contraste.
2. **¿Qué representa el valor p?** Bajo H0 y sus supuestos, es la probabilidad de obtener un estadístico tan extremo como el observado o más. No es la probabilidad de que H0 sea verdadera.
3. **¿Qué significa rechazar H0?** Que el resultado es suficientemente incompatible con H0 al nivel α elegido. Existe riesgo de error de tipo I; el rechazo no identifica por sí solo la causa del fallo.
4. **¿Qué diferencia existe entre Chi-cuadrado y KS?** Chi-cuadrado compara frecuencias agrupadas y depende de los intervalos y de frecuencias esperadas adecuadas. KS usa los datos ordenados sin agrupar y la máxima distancia entre la ECDF y la CDF teórica continua completamente especificada.
5. **¿Por qué una prueba no demuestra aleatoriedad verdadera?** Una muestra finita y un conjunto limitado de contrastes solo pueden detectar ciertas desviaciones. Un algoritmo determinista puede superarlos y conservar dependencias y estructura; no rechazar H0 no equivale a demostrarla.

## 8. Evidencias y límites

`resultados/comparacion/validacion.csv` registra la verificación cruzada de las dos configuraciones y los cuatro tamaños Monte Carlo. Los CSV de secuencias, frecuencias, contrastes y tiempos permiten reproducir las tablas. Los casos básicos ejecutados quedan en `resultados/verificacion_python.txt` y `verificacion_java.txt` al usar `ejecutar_todo.ps1`. La lista de requisitos de la guía y su evidencia está en el README. No se declaran pruebas ejecutadas únicamente por generar este informe: los registros son la evidencia de su ejecución.

La fuente de requisitos es la guía original, páginas 1–7. Su bibliografía solo menciona «Diapositivas semana 6», que no fueron proporcionadas; no se les atribuye contenido ni se inventan referencias. No quedan actividades de implementación pendientes en la ejecución verificada que acompaña el proyecto.
"""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")
