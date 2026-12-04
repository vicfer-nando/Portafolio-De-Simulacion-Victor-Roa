package ape006;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

public final class Benchmark {
    public static final int[] TAMANOS = {1000, 10000, 100000, 1000000};
    public static final int REPETICIONES = 5;
    public static final int CALENTAMIENTOS = 3;
    private static volatile long consumo;
    public record Estimacion(long dentro, double pi) {}
    public record Medicion(int n, int repeticion, double segundos) {}
    public record Resumen(int n, long dentro, double pi, double error, double segundos) {}
    public record Resultado(List<Resumen> resumen, List<Medicion> mediciones) {}

    private Benchmark() {}

    public static Estimacion estimarPi(LCG.Parametros parametros, int n) {
        LCG.validarCantidad(n);
        LCG generador = new LCG(parametros);
        long dentro = 0;
        for (int i = 0; i < n; i++) {
            double x = generador.siguienteUniforme();
            double y = generador.siguienteUniforme();
            if (x * x + y * y <= 1.0) dentro++;
        }
        return new Estimacion(dentro, 4.0 * dentro / n);
    }

    public static Resultado medir(LCG.Parametros parametros) {
        for (int i = 0; i < CALENTAMIENTOS; i++) {
            consumo = estimarPi(parametros, TAMANOS[TAMANOS.length - 1]).dentro();
        }
        List<Resumen> resumen = new ArrayList<>();
        List<Medicion> mediciones = new ArrayList<>();
        for (int n : TAMANOS) {
            double[] tiempos = new double[REPETICIONES];
            Estimacion estimacion = null;
            for (int r = 0; r < REPETICIONES; r++) {
                long inicio = System.nanoTime();
                estimacion = estimarPi(parametros, n);
                double segundos = (System.nanoTime() - inicio) / 1_000_000_000.0;
                consumo = estimacion.dentro(); // Resultado observable fuera del intervalo medido.
                tiempos[r] = segundos;
                mediciones.add(new Medicion(n, r + 1, segundos));
            }
            Arrays.sort(tiempos);
            resumen.add(new Resumen(n, estimacion.dentro(), estimacion.pi(),
                Math.abs(estimacion.pi() - Math.PI), tiempos[REPETICIONES / 2]));
        }
        return new Resultado(resumen, mediciones);
    }
}
