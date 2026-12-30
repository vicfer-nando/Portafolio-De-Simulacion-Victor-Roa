# APE 7 · Estimación de π mediante Monte Carlo

Práctica de Simulación de Sistemas, Universidad Nacional de Loja. Estudiante: **Victor Fernando Roa Carrión**, quinto ciclo. Docente: José O. Guamán Q. Se implementa el mismo LCG y el mismo algoritmo escalar en Python y Java para analizar precisión, tiempo y reproducibilidad.

## Inicio rápido en GNU/Linux

En Ubuntu 24.04 se recomienda Bash, Python 3.12 con venv y pip, y JDK 17. Desde la raíz del repositorio:

```bash
bash Unidad2/Practica-07/linux.sh
```

Desde `Practica-07` basta con `bash linux.sh`. El script prepara un entorno virtual local. La primera instalación requiere acceso a los paquetes. Actualiza los resultados, el informe y el README. Admite semilla, repeticiones y calentamientos.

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

## Ejecución completa desde Practica-07

```bash
bash linux.sh
# Opcional, con parámetros personalizados
bash linux.sh 7 5 5
```

El flujo crea `.venv-linux`, instala dependencias, compila Java, ejecuta las pruebas y compara los resultados. Los archivos generados sustituyen los anteriores. Los parámetros predeterminados son 42, 5 y 5.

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
