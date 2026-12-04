"""Actualiza únicamente las tablas de resultados del README a partir de CSV reales."""

import csv
from pathlib import Path
import re

RAIZ = Path(__file__).resolve().parents[1]


def filas(nombre):
    with (RAIZ / 'resultados/comparacion' / nombre).open(encoding='utf-8', newline='') as archivo:
        return list(csv.DictReader(archivo))


def tabla(cabecera, datos):
    return '\n'.join(['| ' + ' | '.join(cabecera) + ' |',
                      '| ' + ' | '.join(['---'] * len(cabecera)) + ' |',
                      *['| ' + ' | '.join(map(str, fila)) + ' |' for fila in datos]])


def main():
    ruta = RAIZ / 'README.md'
    texto = ruta.read_text(encoding='utf-8')
    observaciones = [f for f in filas('primeras_20_observaciones.csv') if f['semilla'] == '12345']
    if len(observaciones) != 20:
        raise ValueError('Se necesitan los resultados predeterminados')
    bloques = {'OBSERVACIONES': tabla(['n', 'X Python', 'X Java', 'U Python', 'U Java', 'Coincidencia'],
               [[f[k] for k in ['observacion', 'x_python', 'x_java', 'u_python', 'u_java', 'coincidencia']]
                for f in observaciones])}
    bloques['ESTADISTICAS'] = tabla(['Semilla', 'Indicador', 'Python', 'Java'],
                                  [[f[k] for k in ['semilla', 'indicador', 'python', 'java']]
                                   for f in filas('comparacion_estadistica.csv')])
    resumen = (RAIZ / 'resultados/comparacion/resumen_comparacion.txt').read_text(encoding='utf-8')
    bloques['COMPARACION'] = '```text\n' + resumen.rstrip() + '\n```'
    for nombre, contenido in bloques.items():
        inicio, fin = f'<!-- INICIO_{nombre} -->', f'<!-- FIN_{nombre} -->'
        texto, cuenta = re.subn(re.escape(inicio) + r'.*?' + re.escape(fin),
                               lambda _: inicio + '\n' + contenido + '\n' + fin, texto, flags=re.S)
        if cuenta != 1:
            raise ValueError(f'El bloque {nombre} debe aparecer exactamente una vez')
    ruta.write_text(texto, encoding='utf-8', newline='\n')
    print('Tablas del README actualizadas desde los resultados auténticos.')


if __name__ == '__main__':
    main()
