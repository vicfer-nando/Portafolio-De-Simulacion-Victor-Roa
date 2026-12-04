# Preguntas de control - Práctica N.º 05

## 1. ¿Qué significa pseudoaleatorio?

Es un valor obtenido mediante un algoritmo determinista que busca imitar ciertas
propiedades de una secuencia aleatoria. Aunque los valores parezcan impredecibles
a simple vista, conocer el algoritmo, sus parámetros y su estado permite reproducirlos.
En el LCG cada nuevo estado se calcula a partir del anterior mediante una congruencia.

## 2. ¿Qué función cumple la semilla?

La semilla es el estado inicial X0. Con los mismos parámetros y semilla se reproduce
exactamente la misma secuencia, algo útil para depurar o repetir una simulación.
X0 no es la primera observación: esta es X1. Cambiar de 12345 a 54321 cambia el
punto de inicio dentro del mismo ciclo del generador principal; no garantiza independencia.

## 3. ¿Qué significa período?

Es la longitud del ciclo que se repite en la evolución de los estados. Si existe
un tramo transitorio, ese tramo no forma parte del período del ciclo.
Con a=5, c=1, m=16 y X0=0, el ciclo contiene 16 estados antes de volver a 0.
El generador principal tiene período completo 2^32 por el teorema de Hull-Dobell.

## 4. ¿Qué ocurre si se utilizan parámetros inadecuados?

Pueden aparecer ciclos cortos, estados absorbentes y estructuras que deterioran
el comportamiento estadístico. Con a=2, c=0, m=16 y X0=1 se obtiene
1 → 2 → 4 → 8 → 0 → 0. Hay cuatro estados transitorios y un ciclo de longitud
uno en cero. Contar cinco estados distintos como si fueran el período sería incorrecto.

## 5. ¿Qué ventaja tiene implementar el mismo algoritmo en dos lenguajes?

Permite verificar la reproducibilidad y descubrir errores de tipos numéricos,
desbordamiento, división entera o indexación. La coincidencia de todas las
observaciones confirma la consistencia entre implementaciones para las configuraciones
probadas. No demuestra por sí sola que el generador tenga buena calidad estadística.
