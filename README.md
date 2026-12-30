# Simulación · Portafolio de prácticas

Universidad Nacional de Loja · Computación · Ciclo 5

**Estudiante** · Víctor Fernando Roa Carrión

**Docente** · José Oswaldo Guamán Quinche

[![APE en Ubuntu](https://github.com/vicfer-nando/Portafolio-De-Simulacion-Victor-Roa/actions/workflows/ape-ubuntu.yml/badge.svg?branch=main)](https://github.com/vicfer-nando/Portafolio-De-Simulacion-Victor-Roa/actions/workflows/ape-ubuntu.yml)

Este portafolio reúne diez prácticas de simulación. La primera unidad estudia modelos de lluvia, población, líneas de espera y epidemias. La segunda compara generadores pseudoaleatorios y métodos de muestreo con sus resultados teóricos.

Cada fila enlaza las instrucciones de la práctica y su informe. Para la demostración, ejecuta el comando de la fila y contrasta la salida con las tablas y gráficas del PDF.

## Preparación en GNU/Linux

En Ubuntu 24.04, instala una vez las herramientas para las dos unidades. Cada práctica es independiente. Si ya tienes el repositorio, omite la clonación y abre una terminal en su raíz.

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip openjdk-17-jdk fonts-dejavu-core
git clone https://github.com/vicfer-nando/Portafolio-De-Simulacion-Victor-Roa.git
cd Portafolio-De-Simulacion-Victor-Roa
```

Elige **una fila** y ejecuta su comando. Los lanzadores preparan entornos locales independientes y guardan las gráficas sin pantalla. La primera instalación de paquetes requiere Internet. Las ejecuciones pueden sobrescribir resultados anteriores. Para conservarlos, trabaja en una copia limpia.

## Unidad 1 · Modelos de simulación

| Práctica y documentación | Informe | Entorno recomendado | Comando desde la raíz |
|---|---|---|---|
| [01 · Índice de lluvia](Unidad1/Practica-01/README.md) | [PDF 01](Unidad1/Practica-01/Reporte-Tecnico-APE-01.pdf) | Python 3.12 con venv y pip | `bash Unidad1/Practica-01/linux.sh` |
| [02 · Crecimiento poblacional](Unidad1/Practica-02/README.md) | [PDF 02](Unidad1/Practica-02/Reporte-Tecnico-APE-02.pdf) | Python 3.12 con venv y pip | `bash Unidad1/Practica-02/linux.sh` |
| [03 · Cola M/M/1 con SimPy](Unidad1/Practica-03/simul_lineas_espera/README.md) | [PDF 03](Unidad1/Practica-03/Reporte-Tecnico-APE-03.pdf) | Python 3.12 con venv y pip | `bash Unidad1/Practica-03/linux.sh` |
| [04 · Modelo SIR en Java](Unidad1/Practica-04/Practica%204/README.md) | [PDF 04](Unidad1/Practica-04/Reporte-Tecnico-APE-04.pdf) | JDK 17 | `bash Unidad1/Practica-04/linux.sh` |

## Unidad 2 · Números aleatorios y distribuciones

| Práctica y documentación | Informe | Entorno recomendado | Comando desde la raíz |
|---|---|---|---|
| [05 · Generador congruencial lineal](Unidad2/Practica-05/README.md) | [PDF 05](Unidad2/Practica-05/Reporte-Tecnico-APE-05.pdf) | Python 3.12 con venv y pip y JDK 17 | `bash Unidad2/Practica-05/linux.sh` |
| [06 · Chi-cuadrado y Kolmogórov-Smirnov](Unidad2/Practica-06/README.md) | [PDF 06](Unidad2/Practica-06/Reporte-Tecnico-APE-06.pdf) | Python 3.12 con venv y pip y JDK 17 | `bash Unidad2/Practica-06/linux.sh` |
| [07 · Estimación de π por Monte Carlo](Unidad2/Practica-07/README.md) | [PDF 07](Unidad2/Practica-07/Reporte-Tecnico-APE-07.pdf) | Python 3.12 con venv y pip y JDK 17 | `bash Unidad2/Practica-07/linux.sh` |
| [08 · Transformada inversa](Unidad2/Practica-08/README.md) | [PDF 08](Unidad2/Practica-08/Reporte-Tecnico-APE-08.pdf) | Python 3.12 con venv y pip | `bash Unidad2/Practica-08/linux.sh` |
| [09 · Aceptación y rechazo](Unidad2/Practica-09/README.md) | [PDF 09](Unidad2/Practica-09/Reporte-Tecnico-APE-09.pdf) | Python 3.12 con venv y pip | `bash Unidad2/Practica-09/linux.sh` |
| [10 · Distribuciones de probabilidad](Unidad2/Practica-10/README.md) | [PDF 10](Unidad2/Practica-10/Reporte-Tecnico-APE-10.pdf) | Python 3.12 con venv y pip | `bash Unidad2/Practica-10/linux.sh` |

## Verificación en Ubuntu

El flujo [APE en Ubuntu](https://github.com/vicfer-nando/Portafolio-De-Simulacion-Victor-Roa/actions/workflows/ape-ubuntu.yml) ejecuta cada práctica en una máquina independiente con Ubuntu 24.04, Python 3.12 y JDK 17. Usa los mismos lanzadores de la tabla y comprueba archivos de salida o pruebas automatizadas según la práctica. Las gráficas se guardan sin abrir ventanas.

Consulta la [ejecución de las diez prácticas](https://github.com/vicfer-nando/Portafolio-De-Simulacion-Victor-Roa/actions/runs/52693246349) o abre el historial desde la insignia. Para repetir la validación con permisos de escritura, selecciona **Actions → APE en Ubuntu → Run workflow**, elige `main` y confirma. Abre el trabajo de cada carpeta para consultar su resultado.

Los recursos de los informes están en `assets/`. La herramienta de impresión en `tools/` es opcional.
