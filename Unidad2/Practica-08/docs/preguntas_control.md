# Preguntas de control

## 1. ¿Por qué es necesario generar primero números aleatorios uniformes para aplicar el método de la Transformada Inversa?

La variable uniforme proporciona probabilidades distribuidas de manera uniforme entre cero y uno. Al introducir esas probabilidades en la función inversa de la distribución acumulada deseada, se obtienen valores con esa distribución. Para una acumulada continua y estrictamente creciente, si `X = F⁻¹(U)`, entonces `P(X ≤ x) = P(U ≤ F(x)) = F(x)`.

En la implementación se emplea el intervalo abierto `(0,1)` para evitar los extremos de la transformación, especialmente `U = 1`, que produciría un logaritmo no finito. Los números proceden de un generador pseudoaleatorio reproducible.

## 2. ¿Qué relación existe entre la función de distribución acumulada y su función inversa?

La función acumulada `F(x)` entrega la probabilidad de que la variable sea menor o igual que `x`. Su inversa, también llamada función cuantil, recibe una probabilidad `u` y devuelve el valor que la alcanza. En el caso continuo y estrictamente creciente se cumple `F(F⁻¹(u)) = u`.

Para la distribución exponencial, `u = 1 - exp(-λx)` se despeja como `x = -ln(1-u)/λ`. En distribuciones que no son estrictamente crecientes se utiliza la inversa generalizada `F⁻¹(u) = inf{x : F(x) ≥ u}`.

## 3. ¿Por qué la distribución exponencial presenta una mayor concentración de valores cerca de cero?

Su densidad `f(x) = λ exp(-λx)` tiene su máximo en cero y decrece a medida que aumenta `x`. Por eso, entre intervalos de igual longitud, los situados cerca de cero reúnen mayor probabilidad que los situados más lejos. Por ejemplo, para `λ = 1`, la probabilidad de esperar entre 0 y 1 es aproximadamente 0.632, mientras que la de esperar entre 2 y 3 es aproximadamente 0.086.

Una variable continua tiene probabilidad cero de tomar un valor exacto; la concentración se refiere a intervalos, no a una probabilidad positiva de obtener exactamente cero.

## 4. ¿Qué sucede con la media y la varianza cuando aumenta el parámetro λ?

Ambas disminuyen: `E[X] = 1/λ` y `Var(X) = 1/λ²`. Al duplicar la tasa, la media se reduce a la mitad y la varianza a la cuarta parte. Una tasa mayor representa eventos más frecuentes y, por tanto, tiempos de espera más cortos. Para las tasas 0.5, 1 y 2, las medias teóricas son 2, 1 y 0.5; las varianzas son 4, 1 y 0.25.

## 5. ¿Por qué existen diferencias entre las medidas estadísticas experimentales y teóricas?

Los valores teóricos describen la distribución completa, mientras que los experimentales se calculan a partir de una muestra finita. La variabilidad del muestreo produce diferencias incluso cuando el algoritmo es correcto. Al aumentar el tamaño de muestra suele mejorar la aproximación, pero el error de una ejecución concreta no tiene por qué disminuir de forma monótona.

La semilla permite repetir un experimento; no elimina su variabilidad estadística. Aquí se calcula la varianza con divisor `N` (`ddof=0`) para describir el conjunto simulado completo. Como estimador de una varianza poblacional desconocida tiene un pequeño sesgo: su esperanza es `(N-1)/N` veces la varianza teórica. La corrección `N-1` responde a otro objetivo y no se mezcla con esta convención.

## 6. ¿Qué ventajas ofrece el método de la Transformada Inversa frente a la generación directa de variables aleatorias?

Permite estudiar de forma explícita cómo una probabilidad uniforme se convierte en un valor de la distribución objetivo. Si la inversa tiene una expresión sencilla, como en la exponencial, la implementación es breve, vectorizable y fácil de verificar mediante la función acumulada.

También permite utilizar los mismos uniformes para comparar varios parámetros de forma controlada. En este proyecto eso implica `Xλ = X1/λ`: las muestras están relacionadas y sus errores porcentuales coinciden. No son tres experimentos independientes.

El método no es necesariamente más rápido ni más preciso que una rutina especializada. Algunas distribuciones carecen de una inversa analítica sencilla, y las bibliotecas pueden emplear algoritmos más eficientes.

## 7. ¿En qué situaciones reales podría utilizarse una distribución exponencial para modelar tiempos de espera?

Puede modelar el tiempo hasta la siguiente llegada de un proceso de Poisson homogéneo: por ejemplo, entre llamadas a una central, entre solicitudes a un servidor o entre llegadas de clientes durante un período con tasa estable. También puede representar la vida útil de componentes cuya tasa instantánea de fallo sea aproximadamente constante.

Estos usos requieren comprobar los supuestos de tasa constante e independencia de los incrementos del proceso. La propiedad de falta de memoria significa que el tiempo ya esperado no cambia la distribución del tiempo restante. Si existen horas punta, envejecimiento del componente o dependencias entre eventos, la distribución exponencial puede resultar inadecuada. El tiempo total que un cliente espera en una cola tampoco es automáticamente exponencial: depende del sistema de atención.
