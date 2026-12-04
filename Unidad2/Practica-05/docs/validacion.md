# Registro de validación - 27 de noviembre de 2026

## Entorno realmente utilizado

- Sistema anfitrión: Microsoft Windows; no se dispone de GNU/Linux ni de una
  distribución WSL instalada. No se instaló ningún sistema operativo ni se cambió
  la configuración del equipo.
- Python 3.13.14 en un entorno virtual aislado del proyecto.
- OpenJDK Temurin 17.0.20.1.
- Matplotlib 3.11.2 y NumPy 2.5.5, instalados desde `requirements.txt`.
- GNU Bash 5.3.15 de Git para la comprobación adicional del script.

## Comprobaciones realizadas

| Comprobación | Resultado |
|---|---|
| Instalación en entorno virtual aislado | Correcta |
| `python -m pip check` dentro de ese entorno | Sin dependencias rotas |
| Python: dos semillas, 10000 observaciones por semilla | Correcto |
| Compilación directa con `javac -encoding UTF-8` | Correcta |
| Ejecución Java con `java.awt.headless=true` | Correcta |
| `unittest`: pruebas unitarias e integración | 13 pruebas correctas |
| Pruebas Java sin frameworks | 60061 comprobaciones correctas |
| Comparación de la semilla 12345 | 10000/10000 coincidencias; 0 diferencias |
| Comparación de la semilla 54321 | 10000/10000 coincidencias; 0 diferencias |
| Estadísticas, recalculadas desde los CSV | Coinciden dentro de tolerancia 1e-12 |
| Rechazo de estados alterados y secuencias truncadas | Correcto; código de salida no cero |
| Argumentos inválidos y muestra mínima de una observación | Correcto |
| Exportación Java con configuración regional alemana | Decimales con punto |
| Generación sin carpetas de resultados previas | Correcta |
| Copia independiente con componentes publicables y ruta con espacios | Correcta |
| Decodificación de PNG y revisión visual de las 15 gráficas | Correcta |
| Comprobación de archivos y enlaces relativos del README | Correcta |
| Sintaxis de Bash (`bash -n`) | Correcta |
| Ejecución conjunta mediante Bash | Finalizó con código 0 |

La prueba de integración copia código, scripts y documentación a un directorio
temporal independiente, compila Java y genera resultados nuevos. Las cuatro
secuencias y las comparaciones publicadas son datos de ejecuciones reales.
El proyecto conserva 29 archivos de resultados, entre ellos 15 PNG.

Para comprobar el script conjunto en el Bash disponible, se utilizó otra copia
independiente con espacios en su ruta. En esa copia se colocó un lanzador temporal
en `.venv/bin/python` que invocaba el Python del entorno aislado; esto adapta la
ubicación del ejecutable al entorno de pruebas. Se ejecutó el script original,
desde fuera de su raíz, con compilación temporal, las dos aplicaciones y el
comparador. No se modificó el script de producción. Esta comprobación aporta
evidencia sobre Bash y las rutas, **pero no equivale a ejecutar GNU/Linux**.

El intérprete global tenía un conflicto previo entre paquetes ajenos al proyecto.
La validación final se realizó en el entorno aislado, donde `pip check` pasó;
no se modificaron los paquetes globales.

## Resultados matemáticos y estadísticos

| Semilla | Media | Varianza poblacional | Desviación | Correlación de rezago 1 |
|---|---:|---:|---:|---:|
| 12345 | 0.4987698479698971 | 0.08301176684699318 | 0.2881176267551036 | −0.015313329079647744 |
| 54321 | 0.49886969981957224 | 0.08358832806562101 | 0.2891164610768834 | −0.0019678461731448007 |

Los estados enteros y normalizados coinciden entre los dos lenguajes; las
correlaciones pueden diferir en la última cifra por el método de suma.
El período principal es 4294967296 por Hull-Dobell. No hubo repeticiones en
las muestras de 10000 estados de cada semilla. El ejemplo pequeño tiene ciclo
16 sin transitorio; el ejemplo inadecuado tiene transitorio 4 y ciclo 1 en cero.
Cambiar la semilla conserva el período y cambia el punto de inicio del mismo ciclo.

## Comprobaciones pendientes de otro entorno

- Ejecución real en Ubuntu o Debian, incluyendo instalación y Bash sin adaptación.
- Ejecución real con Python 3.10, la versión mínima declarada.
- Primera ejecución del workflow en GitHub Actions. Está configurado para Ubuntu,
  Python 3.10 y 3.13 con JDK 17, pero no se ha publicado ni ejecutado remotamente.

No se han realizado commits, pushes ni publicaciones automáticas.
