package ape006;

import java.util.Arrays;
import org.apache.commons.math3.special.Gamma;
import org.apache.commons.math3.stat.inference.KolmogorovSmirnovTest;

public final class PruebasEstadisticas {
    public static final double ALPHA = 0.05;
    public static final int INTERVALOS = 10;
    public record Chi(double estadistico, int gl, double p, long[] observadas, double esperada) {}
    public record KS(double dMas, double dMenos, double d, double p) {}

    private PruebasEstadisticas() {}

    private static void validar(double[] valores) {
        if (valores == null || valores.length == 0) {
            throw new IllegalArgumentException("Se requiere una muestra no vacía");
        }
        for (double valor : valores) {
            if (!Double.isFinite(valor) || valor < 0 || valor >= 1) {
                throw new IllegalArgumentException("Todos los valores deben estar en [0, 1) y ser finitos");
            }
        }
    }

    public static String decision(double p) {
        return p >= ALPHA ? "no se rechaza H0" : "se rechaza H0";
    }

    public static String interpretacion(double p) {
        return p >= ALPHA
            ? "No hay evidencia suficiente contra la uniformidad al 5%; no demuestra H0."
            : "Hay evidencia contra la uniformidad al 5%, bajo los supuestos de la prueba.";
    }

    public static Chi chiCuadrado(double[] valores) {
        validar(valores);
        double esperada = valores.length / (double) INTERVALOS;
        if (esperada < 5) throw new IllegalArgumentException("Chi-cuadrado requiere N >= 50");
        long[] observadas = new long[INTERVALOS];
        for (double valor : valores) {
            observadas[Math.min((int) (valor * INTERVALOS), INTERVALOS - 1)]++;
        }
        double estadistico = 0;
        for (long oi : observadas) {
            estadistico += (oi - esperada) * (oi - esperada) / esperada;
        }
        int gl = INTERVALOS - 1;
        // Supervivencia chi²: Q(gl/2, chi²/2); evita cancelar 1-CDF en la cola.
        double p = Gamma.regularizedGammaQ(gl / 2.0, estadistico / 2.0);
        return new Chi(estadistico, gl, p, observadas, esperada);
    }

    public static KS kolmogorovSmirnov(double[] valores) {
        validar(valores);
        double[] ordenados = valores.clone();
        Arrays.sort(ordenados);
        int n = ordenados.length;
        double dMas = 0, dMenos = 0;
        for (int i = 0; i < n; i++) {
            dMas = Math.max(dMas, (i + 1.0) / n - ordenados[i]);
            dMenos = Math.max(dMenos, ordenados[i] - i / (double) n);
        }
        double d = Math.max(dMas, dMenos);
        // CDF para N finito: Commons Math usa aproximación Pelz-Good para N grande.
        // Si incluso la cota DKW está por debajo del mínimo double, p subdesborda.
        // Evita un residuo espurio de Pelz-Good en colas extremadamente lejanas.
        double logCota = Math.log(2) - 2.0 * n * d * d;
        double p = logCota < Math.log(Double.MIN_VALUE) ? 0
            : Math.max(0, Math.min(1, 1 - new KolmogorovSmirnovTest().cdf(d, n)));
        return new KS(dMas, dMenos, d, p);
    }
}
