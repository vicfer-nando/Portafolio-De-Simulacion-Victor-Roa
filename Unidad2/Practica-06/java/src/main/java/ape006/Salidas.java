package ape006;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;

/** Escritura CSV y presentación: separadas del generador y las pruebas. */
public final class Salidas {
    private Salidas() {}

    public static BufferedWriter abrir(Path ruta, String encabezado) throws IOException {
        Files.createDirectories(ruta.toAbsolutePath().getParent());
        BufferedWriter escritor = Files.newBufferedWriter(ruta, StandardCharsets.UTF_8);
        escritor.write(encabezado);
        escritor.newLine();
        return escritor;
    }

    public static void fila(BufferedWriter escritor, Object... valores) throws IOException {
        for (int i = 0; i < valores.length; i++) {
            if (i > 0) escritor.write(",");
            String valor = String.valueOf(valores[i]);
            escritor.write("\"" + valor.replace("\"", "\"\"") + "\"");
        }
        escritor.newLine();
    }

    public static double[] secuencia(Path ruta, LCG.Parametros parametros, int n) throws IOException {
        LCG generador = new LCG(parametros);
        double[] valores = new double[n];
        long[] vista = new long[Math.min(5, n)];
        try (BufferedWriter escritor = abrir(ruta, "indice,estado,u")) {
            for (int i = 0; i < n; i++) {
                long estado = generador.siguienteEstado();
                valores[i] = estado / (double) parametros.m();
                if (i < vista.length) vista[i] = estado;
                fila(escritor, i + 1, estado, valores[i]);
            }
        }
        System.out.println("Primeros estados: " + Arrays.toString(vista));
        System.out.println("U: " + Arrays.toString(Arrays.copyOf(valores, vista.length)));
        return valores;
    }

    public static void benchmark(Path salida, Benchmark.Resultado resultado) throws IOException {
        try (BufferedWriter resumen = abrir(salida.resolve("benchmark.csv"),
                 "n,dentro,pi_estimado,error_absoluto,tiempo_s,repeticiones,calentamientos");
             BufferedWriter mediciones = abrir(salida.resolve("mediciones.csv"),
                 "n,repeticion,tiempo_s")) {
            for (Benchmark.Resumen r : resultado.resumen()) {
                fila(resumen, r.n(), r.dentro(), r.pi(), r.error(), r.segundos(),
                    Benchmark.REPETICIONES, Benchmark.CALENTAMIENTOS);
            }
            for (Benchmark.Medicion m : resultado.mediciones()) {
                fila(mediciones, m.n(), m.repeticion(), m.segundos());
            }
        }
    }
}
