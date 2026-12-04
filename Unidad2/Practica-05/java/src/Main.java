import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/** Aplicación de consola Java independiente para la Práctica N.º 05. */
public final class Main {
    private Main() { }

    public static void exportarSecuencia(Path ruta, long[] estados) throws IOException {
        try (BufferedWriter w = Files.newBufferedWriter(ruta, StandardCharsets.UTF_8)) {
            w.write("observacion,x,u\n");
            for (int i = 0; i < estados.length; i++)
                w.write((i + 1) + "," + estados[i] + "," + Double.toString((double) estados[i] / GeneradorLCG.M) + "\n");
        }
    }

    public static void ejecutar(long semilla, long alternativa, int n, Path salida) throws IOException {
        GeneradorLCG.validarCantidad(n);
        if (semilla == alternativa) throw new IllegalArgumentException("Las dos semillas deben ser distintas");
        Map<Long, GeneradorLCG> generadores = new LinkedHashMap<>();
        generadores.put(semilla, new GeneradorLCG(semilla));
        generadores.put(alternativa, new GeneradorLCG(alternativa));
        Files.createDirectories(salida);
        System.out.printf(Locale.ROOT, "Práctica N.º 05 - Java%na=%d; c=%d; m=%d; N=%d; semillas=%d, %d%n",
            GeneradorLCG.A, GeneradorLCG.C, GeneradorLCG.M, n, semilla, alternativa);
        Map<Long, long[]> experimentos = new LinkedHashMap<>();
        Map<Long, double[]> normalizados = new LinkedHashMap<>();
        StringBuilder estadisticas = new StringBuilder(), configuracion = new StringBuilder("a,c,m,semilla,observaciones\n");
        for (var entrada : generadores.entrySet()) {
            long s = entrada.getKey();
            long[] estados = entrada.getValue().generar(n);
            double[] u = entrada.getValue().normalizar(estados);
            experimentos.put(s, estados); normalizados.put(s, u);
            exportarSecuencia(salida.resolve("secuencia_semilla_" + s + ".csv"), estados);
            Map<String, Double> resumen = Estadisticas.calcular(u);
            System.out.println("\nSemilla " + s + ": primeras " + Math.min(20, n) + " observaciones (X0 no se incluye)");
            for (int i = 0; i < Math.min(20, n); i++)
                System.out.printf(Locale.ROOT, "%3d  X=%10d  U=%.17g%n", i + 1, estados[i], u[i]);
            if (estadisticas.length() == 0) estadisticas.append("semilla,").append(String.join(",", resumen.keySet())).append('\n');
            estadisticas.append(s);
            for (var dato : resumen.entrySet()) {
                System.out.println("  " + dato.getKey() + ": " + (dato.getValue() == null ? "no definida" : dato.getValue()));
                estadisticas.append(',').append(dato.getValue() == null ? "" : Double.toString(dato.getValue()));
            }
            estadisticas.append('\n');
            configuracion.append(GeneradorLCG.A).append(',').append(GeneradorLCG.C).append(',')
                .append(GeneradorLCG.M).append(',').append(s).append(',').append(n).append('\n');
            Graficas.secuencia(u, s, s == semilla ? salida : salida.resolve("semilla_" + s));
        }
        Files.writeString(salida.resolve("estadisticas.csv"), estadisticas, StandardCharsets.UTF_8);
        Files.writeString(salida.resolve("configuracion.csv"), configuracion, StandardCharsets.UTF_8);
        String informe = AnalisisPeriodo.informe(experimentos);
        Files.writeString(salida.resolve("analisis_periodo.txt"), informe, StandardCharsets.UTF_8);
        Graficas.compararSemillas(normalizados, salida);
        System.out.println("\n" + informe);
        int coincidencias = 0;
        for (int i = 0; i < n; i++) if (experimentos.get(semilla)[i] == experimentos.get(alternativa)[i]) coincidencias++;
        System.out.println("Comparación de semillas: " + coincidencias + "/" + n + " estados iguales en la misma posición.");
        System.out.println("Las semillas comienzan en posiciones diferentes del mismo ciclo; no garantizan independencia.");
        System.out.println("Referencia continua: media=0.5; varianza=1/12; desviación=sqrt(1/12).");
        System.out.println("Los valores están en una rejilla discreta. Momentos cercanos no prueban calidad ni independencia.");
        System.out.println("Resultados: " + salida);
    }

    public static void main(String[] args) throws IOException {
        if (args.length == 1 && args[0].equals("--help")) {
            System.out.println("Uso: Main [--semilla 12345] [--semilla-alternativa 54321] [--cantidad 10000] [--salida resultados/java]");
            return;
        }
        try {
            Set<String> permitidas = Set.of("--semilla", "--semilla-alternativa", "--cantidad", "--salida");
            Map<String, String> opciones = new LinkedHashMap<>();
            if (args.length % 2 != 0) throw new IllegalArgumentException("Cada opción necesita un valor; consulte --help");
            for (int i = 0; i < args.length; i += 2) {
                if (!permitidas.contains(args[i]) || opciones.put(args[i], args[i + 1]) != null)
                    throw new IllegalArgumentException("Opción desconocida o repetida: " + args[i]);
            }
            ejecutar(Long.parseLong(opciones.getOrDefault("--semilla", "12345")),
                Long.parseLong(opciones.getOrDefault("--semilla-alternativa", "54321")),
                Integer.parseInt(opciones.getOrDefault("--cantidad", "10000")),
                Path.of(opciones.getOrDefault("--salida", "resultados/java")));
        } catch (IllegalArgumentException e) {
            System.err.println("Error: " + e.getMessage());
            System.exit(2);
        }
    }
}
