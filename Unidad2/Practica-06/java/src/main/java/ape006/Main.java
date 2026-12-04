package ape006;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;
import static ape006.PruebasEstadisticas.*;

public final class Main {
    private Main() {}

    public static void main(String[] args) throws IOException {
        try {
            Map<String, String> opciones = opciones(args);
            LCG.Parametros principal = new LCG.Parametros(
                Long.parseLong(opciones.getOrDefault("semilla", "42")),
                Long.parseLong(opciones.getOrDefault("a", "1664525")),
                Long.parseLong(opciones.getOrDefault("c", "1013904223")),
                Long.parseLong(opciones.getOrDefault("m", "4294967296")));
            int n = Integer.parseInt(opciones.getOrDefault("n", "10000"));
            if (n < 50) throw new IllegalArgumentException("La ejecución completa requiere N >= 50");
            Path salida = Path.of(opciones.getOrDefault("salida", "resultados/java"));
            ejecutar(principal, n, salida);
        } catch (IllegalArgumentException error) {
            System.err.println("Error: " + error.getMessage());
            System.err.println("Uso: ape006.Main [--semilla 42 --a 1664525 --c 1013904223 "
                + "--m 4294967296 --n 10000 --salida resultados/java]");
            System.exit(2);
        }
    }

    private static Map<String, String> opciones(String[] args) {
        Map<String, String> opciones = new HashMap<>();
        for (int i = 0; i < args.length; i += 2) {
            if (i + 1 == args.length || !args[i].matches("--(semilla|a|c|m|n|salida)")) {
                throw new IllegalArgumentException("Opción desconocida o sin valor");
            }
            if (opciones.put(args[i].substring(2), args[i + 1]) != null) {
                throw new IllegalArgumentException("Opción duplicada: " + args[i]);
            }
        }
        return opciones;
    }

    private static void ejecutar(LCG.Parametros principal, int n, Path salida) throws IOException {
        String[] nombres = {"principal", "deficiente"};
        LCG.Parametros[] configuraciones = {principal, LCG.DEFICIENTE};
        try (BufferedWriter parametros = Salidas.abrir(salida.resolve("parametros.csv"),
                 "configuracion,semilla,a,c,m,n,alpha,intervalos,p_ks_metodo");
             BufferedWriter resumen = Salidas.abrir(salida.resolve("pruebas.csv"),
                 "configuracion,n,chi2,gl,p_chi,decision_chi,interpretacion_chi,"
                 + "d_mas,d_menos,ks,p_ks,decision_ks,interpretacion_ks");
             BufferedWriter frecuencias = Salidas.abrir(salida.resolve("frecuencias.csv"),
                 "configuracion,inferior,superior_excluido,observada,esperada")) {
            for (int k = 0; k < nombres.length; k++) {
                String nombre = nombres[k];
                LCG.Parametros config = configuraciones[k];
                System.out.println("\n" + nombre);
                double[] valores = Salidas.secuencia(salida.resolve("secuencia_" + nombre + ".csv"), config, n);
                Chi chi = chiCuadrado(valores);
                KS ks = kolmogorovSmirnov(valores);
                Salidas.fila(parametros, nombre, config.semilla(), config.a(), config.c(), config.m(),
                    n, ALPHA, INTERVALOS, "distribucion_finita_biblioteca");
                Salidas.fila(resumen, nombre, n, chi.estadistico(), chi.gl(), chi.p(),
                    decision(chi.p()), interpretacion(chi.p()), ks.dMas(), ks.dMenos(), ks.d(),
                    ks.p(), decision(ks.p()), interpretacion(ks.p()));
                for (int i = 0; i < INTERVALOS; i++) {
                    Salidas.fila(frecuencias, nombre, i / (double) INTERVALOS,
                        (i + 1) / (double) INTERVALOS, chi.observadas()[i], chi.esperada());
                }
                System.out.println("Observadas: " + Arrays.toString(chi.observadas())
                    + "; esperada por intervalo: " + chi.esperada());
                System.out.printf("Chi²=%.10g; gl=%d; p=%.10g; %s%n", chi.estadistico(), chi.gl(), chi.p(), decision(chi.p()));
                System.out.println(interpretacion(chi.p()));
                System.out.printf("D+=%.10g; D-=%.10g; D=%.10g; p=%.10g; %s%n", ks.dMas(), ks.dMenos(), ks.d(), ks.p(), decision(ks.p()));
                System.out.println(interpretacion(ks.p()));
            }
        }
        Salidas.benchmark(salida, Benchmark.medir(principal));
        System.out.println("\nResultados Java: " + salida.toAbsolutePath());
    }
}
