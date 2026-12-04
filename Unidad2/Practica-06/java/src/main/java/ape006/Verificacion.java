package ape006;

import java.util.Arrays;
import org.apache.commons.math3.distribution.UniformRealDistribution;
import org.apache.commons.math3.stat.inference.ChiSquareTest;
import org.apache.commons.math3.stat.inference.KolmogorovSmirnovTest;

/** Comprobaciones pequeñas sin añadir un framework de pruebas. */
public final class Verificacion {
    private static int comprobaciones;
    private Verificacion() {}

    private static void exigir(boolean condicion, String mensaje) {
        comprobaciones++;
        if (!condicion) throw new AssertionError(mensaje);
    }

    private static void cercano(double actual, double esperado, double tolerancia) {
        exigir(Double.isFinite(actual) && Math.abs(actual - esperado) <= tolerancia,
            "Esperado " + esperado + ", recibido " + actual);
    }

    private static void invalido(Runnable accion) {
        boolean rechazado = false;
        try { accion.run(); } catch (IllegalArgumentException esperado) { rechazado = true; }
        exigir(rechazado, "Se aceptó una entrada inválida");
    }

    public static void main(String[] args) {
        LCG generador = new LCG(LCG.PRINCIPAL);
        for (long esperado : new long[]{1083814273L, 378494188L, 2479403867L, 955863294L, 1613448261L}) {
            exigir(generador.siguienteEstado() == esperado, "Estado LCG conocido");
        }
        generador = new LCG(new LCG.Parametros(1, 5, 1, 8));
        for (long esperado : new long[]{6, 7, 4, 5, 2, 3, 0, 1}) {
            exigir(generador.siguienteEstado() == esperado, "Período ocho");
        }
        exigir(new LCG(new LCG.Parametros(0, 0, 0, 2)).siguienteEstado() == 0, "Estado cero");
        exigir(new LCG(LCG.DEFICIENTE).siguienteEstado() == 1, "Punto fijo");
        invalido(() -> new LCG.Parametros(-1, 5, 1, 8));
        invalido(() -> new LCG.Parametros(0, 1, 0, 1));
        invalido(() -> new LCG.Parametros(0, 8, 1, 8));
        invalido(() -> new LCG.Parametros(0, 1, -1, 8));
        invalido(() -> new LCG.Parametros(0, 4294967295L, 1, 4294967296L));
        invalido(() -> new LCG.Parametros(0, 0, 0, (1L << 53) + 1));
        exigir(new LCG(new LCG.Parametros(0, 1, 0, 1L << 53)).siguienteEstado() == 0, "Módulo máximo");
        invalido(() -> LCG.validarCantidad(0));
        invalido(() -> Benchmark.estimarPi(LCG.PRINCIPAL, -1));
        for (double[] datos : new double[][]{{}, {-0.1}, {1}, {Double.NaN}, {Double.POSITIVE_INFINITY}}) {
            invalido(() -> PruebasEstadisticas.kolmogorovSmirnov(datos));
            invalido(() -> PruebasEstadisticas.chiCuadrado(datos));
        }
        invalido(() -> PruebasEstadisticas.chiCuadrado(new double[49]));
        double[] fronteras = new double[50];
        for (int i = 0; i < 50; i++) fronteras[i] = (i % 10) / 10.0;
        var chi = PruebasEstadisticas.chiCuadrado(fronteras);
        cercano(chi.estadistico(), 0, 0);
        cercano(chi.p(), 1, 0);
        exigir(Arrays.stream(chi.observadas()).allMatch(x -> x == 5), "Intervalos semiabiertos");
        Arrays.fill(fronteras, Math.nextDown(1.0));
        exigir(PruebasEstadisticas.chiCuadrado(fronteras).observadas()[9] == 50, "Frontera superior");
        var ks = PruebasEstadisticas.kolmogorovSmirnov(new double[]{0.2, 0.2, 0.8, 0.8});
        cercano(ks.dMas(), 0.3, 1e-15);
        cercano(ks.dMenos(), 0.3, 1e-15);
        cercano(PruebasEstadisticas.kolmogorovSmirnov(new double[]{0}).p(), 0, 0);
        cercano(PruebasEstadisticas.kolmogorovSmirnov(new double[]{0.5}).p(), 1, 0);
        double[] muestra = new double[10000];
        generador = new LCG(LCG.PRINCIPAL);
        for (int i = 0; i < muestra.length; i++) muestra[i] = generador.siguienteUniforme();
        chi = PruebasEstadisticas.chiCuadrado(muestra);
        double[] esperadas = new double[10];
        Arrays.fill(esperadas, 1000);
        var referenciaChi = new ChiSquareTest();
        cercano(chi.estadistico(), referenciaChi.chiSquare(esperadas, chi.observadas()), 1e-12);
        cercano(chi.p(), referenciaChi.chiSquareTest(esperadas, chi.observadas()), 1e-12);
        ks = PruebasEstadisticas.kolmogorovSmirnov(muestra);
        var referenciaKS = new KolmogorovSmirnovTest();
        var uniforme = new UniformRealDistribution(0, 1);
        cercano(ks.d(), referenciaKS.kolmogorovSmirnovStatistic(uniforme, muestra), 1e-14);
        cercano(ks.p(), referenciaKS.kolmogorovSmirnovTest(uniforme, muestra), 1e-12);
        long dentro = 0;
        for (int i = 0; i < 2000; i += 2) {
            if (muestra[i] * muestra[i] + muestra[i + 1] * muestra[i + 1] <= 1) dentro++;
        }
        exigir(Benchmark.estimarPi(LCG.PRINCIPAL, 1000).dentro() == dentro, "Pares Monte Carlo");
        exigir(PruebasEstadisticas.decision(0.05).equals("no se rechaza H0"), "Umbral inclusivo");
        exigir(PruebasEstadisticas.decision(Math.nextDown(0.05)).equals("se rechaza H0"), "Umbral inferior");
        System.out.println("Java: " + comprobaciones + " comprobaciones correctas.");
    }
}
