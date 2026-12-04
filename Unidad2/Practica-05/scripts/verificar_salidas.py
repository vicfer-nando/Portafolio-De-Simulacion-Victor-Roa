"""Comprueba la ejecución predeterminada y la integridad de sus imágenes y CSV."""

import csv
from pathlib import Path
import matplotlib.image as mpimg

RAIZ = Path(__file__).resolve().parents[1]


def verificar():
    for lenguaje in ['python', 'java']:
        carpeta = RAIZ / 'resultados' / lenguaje
        for semilla in [12345, 54321]:
            with (carpeta / f'secuencia_semilla_{semilla}.csv').open(encoding='utf-8', newline='') as archivo:
                filas = list(csv.DictReader(archivo))
            if len(filas) != 10000:
                raise ValueError(f'Cantidad incorrecta en {lenguaje}, semilla {semilla}')
        for nombre in ['estadisticas.csv', 'configuracion.csv', 'analisis_periodo.txt']:
            if not (carpeta / nombre).is_file():
                raise ValueError(f'Falta {nombre} en {lenguaje}')
        for nombre in ['secuencia.png', 'histograma.png', 'dispersion.png', 'comparacion_semillas.png',
                       'semilla_54321/secuencia.png', 'semilla_54321/histograma.png', 'semilla_54321/dispersion.png']:
            mpimg.imread(carpeta / nombre)
    carpeta = RAIZ / 'resultados/comparacion'
    for nombre, n in [('comparacion_completa.csv', 20000), ('primeras_20_observaciones.csv', 40),
                      ('comparacion_estadistica.csv', 18)]:
        with (carpeta / nombre).open(encoding='utf-8', newline='') as archivo:
            filas = list(csv.DictReader(archivo))
        if len(filas) != n or any(f['coincidencia'] != 'sí' for f in filas):
            raise ValueError(f'Comparación inválida: {nombre}')
    mpimg.imread(carpeta / 'comparacion_python_java.png')
    if 'Resultado final: CORRECTO' not in (carpeta / 'resumen_comparacion.txt').read_text(encoding='utf-8'):
        raise ValueError('Fallo en el resumen de comparación')
    print('Salidas predeterminadas verificadas: 40000 observaciones, 15 PNG y comparaciones correctas.')


if __name__ == '__main__':
    verificar()
