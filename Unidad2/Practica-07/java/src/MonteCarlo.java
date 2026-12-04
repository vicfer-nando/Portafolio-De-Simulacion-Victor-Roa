/** Bucle escalar equivalente a python/monte_carlo.py. */
public final class MonteCarlo {
    private MonteCarlo() { }

    public static Resultado simular(int n, long semilla) {
        if (n <= 0) throw new IllegalArgumentException("N debe ser un entero positivo.");
        Generador.validarSemilla(semilla);
        long inicio = System.nanoTime();
        Generador generador = new Generador(semilla);
        long dentro = 0;
        for (int i = 0; i < n; i++) {
            double x = generador.uniforme();
            double y = generador.uniforme();
            if (x * x + y * y <= 1.0) dentro++;
        }
        double piEstimado = 4.0 * (dentro / (double) n);
        double tiempoMs = (System.nanoTime() - inicio) / 1_000_000.0;
        return new Resultado(n, semilla, dentro, piEstimado, tiempoMs);
    }
}
