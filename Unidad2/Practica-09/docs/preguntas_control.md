# Preguntas de control: aceptación-rechazo de Von Neumann

## 1. ¿Cuál es el fundamento matemático del método de aceptación-rechazo de Von Neumann?

El método corrige una muestra de una densidad propuesta g mediante una probabilidad de aceptación que depende del candidato. Sean f y g densidades normalizadas y M una constante finita tal que f(x) ≤ M g(x) en todo el soporte de f. Se generan X con densidad g y U uniforme en [0,1], independiente de X, y se acepta X cuando U ≤ f(X)/(M g(X)).

Para un conjunto A, la probabilidad conjunta de que el candidato pertenezca a A y sea aceptado es:

$$P(X\in A,\mathrm{aceptar})=\int_A g(x)\frac{f(x)}{M g(x)}\,dx=\frac{1}{M}\int_A f(x)\,dx.$$

Como la probabilidad total de aceptación es 1/M, al condicionar por la aceptación se obtiene exactamente la distribución de densidad f. Esta es la justificación del algoritmo; el parecido visual de un histograma solo es una comprobación empírica.

## 2. ¿Por qué es necesario utilizar una constante M para aplicar este método?

M convierte g en una envolvente que domina a f y garantiza que la razón f(x)/(M g(x)) sea una probabilidad entre 0 y 1. Debe cumplir M ≥ sup f/g, con g positiva donde f lo sea. Una M menor que ese máximo invalida la envolvente y puede sesgar la generación; recortar las razones mayores que 1 oculta el problema y cambia la distribución generada.

Para f(x)=2x y g(x)=1 sobre [0,1], el máximo es 2, alcanzado en x=1. Por ello M=2 es la menor constante válida. Una M mayor también funciona, pero acepta menos candidatos.

## 3. ¿Qué representa la variable aleatoria uniforme U en el algoritmo?

U es un mecanismo de decisión independiente que acepta un candidato concreto con probabilidad R=f(X)/(M g(X)). Condicionado a X=x, se cumple P(U≤R)=R. Así se pondera cada región de la propuesta según la densidad objetivo.

En el caso f(x)=2x con propuesta uniforme y M=2, un candidato x=0.8 tiene probabilidad de aceptación 0.8. U no es la muestra final ni se debe reutilizar el mismo uniforme que generó X: esa dependencia puede invalidar la distribución de los aceptados.

## 4. ¿Por qué algunos candidatos generados son rechazados?

La propuesta produce candidatos con frecuencias distintas de las requeridas por f. El rechazo elimina el exceso relativo de candidatos en cada región. Se rechaza cuando U>R; en la representación (X,U), estos pares quedan por encima de la frontera R(X).

Para f(x)=2x, g(x)=1 y M=2, la propuesta produce muchos valores pequeños en relación con el objetivo, por lo que esos valores se aceptan con menor probabilidad. Los rechazos forman parte del método y deben contarse al medir su eficiencia. En estos experimentos se conservan también para auditar las decisiones.

## 5. ¿Qué relación existe entre la constante M y la eficiencia del algoritmo?

Para densidades normalizadas y una envolvente válida:

$$P(\mathrm{aceptar})=\int g(x)\frac{f(x)}{M g(x)}\,dx=\frac{1}{M}.$$

La eficiencia teórica es 100/M %. La eficiencia experimental es 100 NA/N %, donde NA es el número de aceptados entre N candidatos, y fluctúa aleatoriamente. Con N fijo, NA sigue una binomial de parámetros N y 1/M bajo la independencia del modelo.

M=2 produce un 50 % teórico; M=3, aproximadamente 33.33 %; M=4/3, un 75 %. La constante mínima válida para una propuesta ofrece la mayor aceptación posible con esa propuesta. Una mayor aceptación no garantiza menor tiempo de ejecución: también importa el costo de generar y evaluar cada candidato.

## 6. ¿Qué consecuencias tiene seleccionar una distribución propuesta muy diferente de la distribución objetivo?

Una propuesta que asigna poca densidad a una región donde f es alta puede exigir una M grande. Entonces disminuye la aceptación y aumenta el trabajo esperado por valor aceptado. Si la propuesta no cubre el soporte objetivo, no existe una envolvente válida; en ciertos modelos, incluso con soporte suficiente, el cociente f/g puede ser no acotado.

Para el objetivo 2x, la propuesta uniforme necesita M=2. La propuesta creciente g₂(x)=0.5+x se ajusta mejor a la forma del objetivo y permite M=4/3. La aceptación teórica aumenta de 50 % a 75 %. La similitud visual por sí sola no basta: lo decisivo es el máximo del cociente f/g y el costo computacional de la propuesta.

## 7. ¿Qué sucede con la precisión de los resultados cuando se incrementa el número de muestras?

Generalmente disminuye la incertidumbre estadística. En estos experimentos se fija el número N de candidatos y la cantidad de aceptados es aleatoria. La desviación típica de la proporción aceptada es √(p(1−p)/N), con p=1/M. Por tanto, al multiplicar N por cuatro, esa desviación típica se reduce a la mitad.

Con más valores aceptados, las medias y los histogramas tienden a representar mejor al objetivo. Esto no garantiza que cada simulación individual esté más cerca del valor teórico: una realización con N=10000 puede tener mayor error que otra con N=5000. Tampoco cambia la eficiencia teórica, que sigue dependiendo de M. Los experimentos independientes no constituyen una sucesión de muestras anidadas.

## 8. ¿En qué situaciones resulta conveniente utilizar aceptación-rechazo en lugar del método de la Transformada Inversa?

Es conveniente cuando evaluar la densidad objetivo resulta sencillo, pero obtener o calcular su acumulada inversa es difícil o costoso, y existe una propuesta fácil de generar con una envolvente razonable. También puede utilizarse con una densidad objetivo conocida hasta una constante de normalización, ajustando la envolvente y la fórmula de eficiencia a ese caso.

La Transformada Inversa genera X=F⁻¹(V) sin rechazos cuando la inversa se puede calcular eficientemente. Para las distribuciones de este proyecto, las inversas serían √V y V^(1/3), de modo que la inversión directa es una alternativa práctica. Aquí se implementa aceptación-rechazo para estudiar explícitamente la selección de candidatos y su eficiencia. La única inversión implementada genera la propuesta alternativa, no reemplaza la generación del objetivo.
