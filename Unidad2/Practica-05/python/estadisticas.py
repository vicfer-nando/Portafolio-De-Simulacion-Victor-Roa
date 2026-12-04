"""Estadística descriptiva poblacional y correlación de Pearson de rezago 1."""

import math


def calcular(valores):
    if not valores or any(not math.isfinite(x) for x in valores):
        raise ValueError("Se requiere una secuencia finita no vacía")
    n = len(valores)
    media = math.fsum(valores) / n
    varianza = math.fsum((x - media) ** 2 for x in valores) / n
    correlacion = None
    if n >= 3:
        izquierda, derecha = valores[:-1], valores[1:]
        mx, my = math.fsum(izquierda) / (n - 1), math.fsum(derecha) / (n - 1)
        sx = math.fsum((x - mx) ** 2 for x in izquierda)
        sy = math.fsum((y - my) ** 2 for y in derecha)
        if sx > 0 and sy > 0:
            correlacion = math.fsum((x - mx) * (y - my) for x, y in zip(izquierda, derecha)) / math.sqrt(sx * sy)
    return dict(cantidad=n, minimo=min(valores), maximo=max(valores), media=media,
                varianza=varianza, desviacion=math.sqrt(varianza),
                error_media_pct=abs(media - 0.5) / 0.5 * 100,
                error_varianza_pct=abs(varianza - 1 / 12) / (1 / 12) * 100,
                correlacion=correlacion)
