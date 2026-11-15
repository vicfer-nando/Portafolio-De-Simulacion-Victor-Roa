# APE 7 · Estimación de π mediante Monte Carlo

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

Entorno de los resultados actuales: Python 3.13.14, NumPy 2.5.1, Pandas 3.0.5, Matplotlib 3.11.2; Temurin/OpenJDK 17.0.20.1; AMD Ryzen 7 7435HS, 16 procesadores lógicos, Windows 11. Detalles en `resultados/entorno_python.json` y `resultados/entorno_java.txt`.

## Ejecución completa

Desde PowerShell, en la raíz:

```powershell
# Funciona en este equipo sin modificar la política de PowerShell:
python ejecutar_todo.py
# Parámetros opcionales:
python ejecutar_todo.py --semilla 7 --repeticiones 5 --calentamientos 5
# Script solicitado, para equipos cuya política permita ejecutar .ps1:
.\ejecutar_todo.ps1
# Semilla opcional; ambos programas recibirán el mismo valor:
.\ejecutar_todo.ps1 -Semilla 7 -Repeticiones 5 -Calentamientos 5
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
.\.venv\Scripts\python.exe -m pip install -r python/requirements.txt
.\.venv\Scripts\python.exe python/test_monte_carlo.py
.\.venv\Scripts\python.exe python/main.py --semilla 42
javac -encoding UTF-8 -d java/bin java/src/*.java
java -cp java/bin Pruebas
java -cp java/bin Main --semilla 42
.\.venv\Scripts\python.exe comparar_resultados.py
.\.venv\Scripts\python.exe python/test_integracion.py
.\.venv\Scripts\python.exe python/graficos.py
.\.venv\Scripts\python.exe python/experimento_semillas.py
.\.venv\Scripts\python.exe generar_documentacion.py
.\.venv\Scripts\python.exe verificar_entrega.py
```

Para comandos individuales en Linux: `python3 -m venv .venv-linux` y utilizar `.venv-linux/bin/python` en los mismos comandos Python. Crear previamente `java/bin` con `mkdir -p java/bin`; los comandos `javac` y `java` son iguales. No hace falta activar el entorno. No se debe comparar un archivo de una semilla con otro de una semilla diferente; la validación lo rechaza.

## Algoritmo y parámetros

`X(n+1) = (1664525*X(n) + 1013904223) mod 4294967296`; `U=X/4294967296`. Semilla predeterminada: 42; válida entre 0 y 4294967295. Cada punto consume dos U consecutivos y se acepta si `x*x+y*y <= 1`. Se reinicia la semilla para cada tamaño y repetición. `π estimado = 4*(dentro/N)`; error absoluto respecto de `math.pi`/`Math.PI`. En Java se usan estados `long`.

## Resultados reales actuales

Ejecución: 12/11/2026 11:03:06 (Guayaquil), semilla 42. Medias de 5 repeticiones después de 5 calentamientos con un millón de puntos; solo se mide el núcleo, sin E/S, gráficos, compilación ni arranque.

| N | π estimado | Error absoluto | Tiempo Python (ms) | Tiempo Java (ms) |
| --- | --- | --- | --- | --- |
| 1 000 | 3.092000000 | 0.049592653590 | 0.420920 | 0.005200 |
| 10 000 | 3.119200000 | 0.022392653590 | 4.244740 | 0.051460 |
| 100 000 | 3.149960000 | 0.008367346410 | 42.336960 | 0.518320 |
| 1 000 000 | 3.142712000 | 0.001119346410 | 417.302360 | 5.167460 |

Menor error: N=1000000, π≈3.142712000. Tiempos condicionados por equipo, versiones, optimizaciones y metodología. La comparación utiliza bucles escalares, sin vectorización de NumPy. Los CSV incluyen medianas, desviaciones y mediciones individuales. El complemento con diez semillas produjo 5 aumentos del error entre tamaños consecutivos: aumentar N mejora la precisión esperada, pero no garantiza mejora estricta en cada trayectoria.

## Validación, gráficos y documentos

`comparar_resultados.py` exige los cuatro tamaños, parámetros y semillas iguales, cinco o más repeticiones/calentamientos, 20 estados y uniformes coincidentes, conteos idénticos y fórmulas correctas. Verifica además media, mediana y desviación contra las mediciones individuales. Tolerancia absoluta de π/error: 1e-14; uniformes y estados: igualdad exacta. Si falla, devuelve código 1 y elimina la consolidación anterior. Resumen: [validación cruzada](resultados/validacion_cruzada.txt); tabla completa: [CSV comparativo](resultados/comparacion_resultados.csv).

Gráficos en `resultados/graficos/`: [simulación](resultados/graficos/simulacion_monte_carlo.png), [convergencia](resultados/graficos/convergencia_pi.png), [error](resultados/graficos/error_absoluto.png) y [tiempos](resultados/graficos/comparacion_tiempos.png).

Entrega académica: [informe completo](documentos/informe_resultados.md) y [guion de demostración](documentos/guion_video_demostracion.md). El informe responde las ocho preguntas de análisis y las cinco de control. Solo queda incorporar el enlace del video que grabará el estudiante. La guía contiene una referencia inconsistente a M/M/1 en la rúbrica; el proyecto desarrolla la estimación de π indicada por sus objetivos y procedimiento. El reporte final en Word se elaboró por separado sobre la plantilla institucional. La bibliografía de la guía oficial también remite a las diapositivas de la semana 6.
