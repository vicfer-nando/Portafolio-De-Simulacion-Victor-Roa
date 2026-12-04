"""Hull-Dobell y experimentos de ciclos acotados; nunca recorre el ciclo grande."""

from math import gcd
from lcg import GeneradorLCG, A, C, M


def hull_dobell(a=A, c=C, m=M):
    GeneradorLCG(0, a, c, m)  # Aplica también la validación de seguridad numérica.
    resto, divisor, primos = m, 2, []
    while divisor * divisor <= resto:
        if resto % divisor == 0:
            primos.append(divisor)
            while resto % divisor == 0:
                resto //= divisor
        divisor += 1
    if resto > 1:
        primos.append(resto)
    condiciones = (gcd(c, m) == 1, all((a - 1) % p == 0 for p in primos),
                   m % 4 != 0 or (a - 1) % 4 == 0)
    return dict(primos=primos, condiciones=condiciones, completo=all(condiciones))


def detectar_ciclo(a, c, m, semilla):
    """Incluye X0 y la repetición final; separa longitud transitoria y período."""
    if not 2 <= m <= 100_000:
        raise ValueError("La demostración experimental admite solo módulos <= 100000")
    g = GeneradorLCG(semilla, a, c, m)
    vistos, estados, x = {}, [], semilla
    while x not in vistos:
        vistos[x] = len(estados)
        estados.append(x)
        x = g.siguiente_entero()
    inicio = vistos[x]
    return dict(estados=estados + [x], transitorio=inicio,
                inicio_ciclo=x, longitud_ciclo=len(estados) - inicio)


def informe(experimentos):
    hd = hull_dobell()
    lineas = ["Práctica N.º 05 - Análisis del período", f"a={A}; c={C}; m={M}",
              f"Factores primos de m: {hd['primos']}",
              f"gcd(c,m)=1: {hd['condiciones'][0]} (c es impar; m=2^32)",
              f"a-1=1664524 divisible por 2: {hd['condiciones'][1]}",
              f"a-1 divisible por 4: {hd['condiciones'][2]}",
              f"Hull-Dobell: período teórico completo = {M} estados.",
              "No se recorre el ciclo completo; la prueba es matemática."]
    for semilla, estados in experimentos.items():
        lineas.append(f"Semilla {semilla}: {len(estados)} observaciones; "
                      f"repeticiones observadas={len(estados) - len(set(estados))}.")
    lineas += ["La ausencia de repeticiones en una muestra no demuestra el período.",
               "Experimentos complementarios (se incluye X0 y la repetición final):"]
    for parametros in [(5, 1, 16, 0), (2, 0, 16, 1)]:
        ciclo = detectar_ciclo(*parametros)
        lineas += [f"a,c,m,semilla={parametros}: {ciclo['estados']}",
                   f"Transitorio={ciclo['transitorio']}; inicio del ciclo={ciclo['inicio_ciclo']}; "
                   f"longitud del ciclo={ciclo['longitud_ciclo']}."]
    lineas.append("En el ejemplo inadecuado, 1,2,4,8 son transitorios y 0 es un punto fijo.")
    return "\n".join(lineas) + "\n"
