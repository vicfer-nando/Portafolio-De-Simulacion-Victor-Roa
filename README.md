# Simulación · Portafolio de prácticas

Universidad Nacional de Loja · Computación · Ciclo 5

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

| Práctica y documentación | Entorno recomendado | Comando desde la raíz |
|---|---|---|
| [01 · Índice de lluvia](Unidad1/Practica-01/README.md) | Python 3.12 con venv y pip | `bash Unidad1/Practica-01/linux.sh` |
| [02 · Crecimiento poblacional](Unidad1/Practica-02/README.md) | Python 3.12 con venv y pip | `bash Unidad1/Practica-02/linux.sh` |
| [03 · Cola M/M/1 con SimPy](Unidad1/Practica-03/simul_lineas_espera/README.md) | Python 3.12 con venv y pip | `bash Unidad1/Practica-03/linux.sh` |
| [04 · Modelo SIR en Java](Unidad1/Practica-04/Practica%204/README.md) | JDK 17 | `bash Unidad1/Practica-04/linux.sh` |

## Unidad 2 · Números aleatorios y distribuciones

| Práctica y documentación | Entorno recomendado | Comando desde la raíz |
|---|---|---|
| [05 · Generador congruencial lineal](Unidad2/Practica-05/README.md) | Python 3.12 con venv y pip y JDK 17 | `bash Unidad2/Practica-05/linux.sh` |
| [06 · Chi-cuadrado y Kolmogórov-Smirnov](Unidad2/Practica-06/README.md) | Python 3.12 con venv y pip y JDK 17 | `bash Unidad2/Practica-06/linux.sh` |
| [07 · Estimación de π por Monte Carlo](Unidad2/Practica-07/README.md) | Python 3.12 con venv y pip y JDK 17 | `bash Unidad2/Practica-07/linux.sh` |
| [08 · Transformada inversa](Unidad2/Practica-08/README.md) | Python 3.12 con venv y pip | `bash Unidad2/Practica-08/linux.sh` |
| [09 · Aceptación y rechazo](Unidad2/Practica-09/README.md) | Python 3.12 con venv y pip | `bash Unidad2/Practica-09/linux.sh` |
| [10 · Distribuciones de probabilidad](Unidad2/Practica-10/README.md) | Python 3.12 con venv y pip | `bash Unidad2/Practica-10/linux.sh` |

## Verificación

En GitHub Actions, el flujo manual **APE en Ubuntu** permite verificar las diez prácticas por separado una vez publicado en la rama predeterminada. Cada tarea muestra la salida y falla si el lanzador devuelve un error. Para una demostración local, consulta el README enlazado y revisa sus resultados.

Los recursos de los informes están en `assets/`. La herramienta de impresión en `tools/` es opcional.
