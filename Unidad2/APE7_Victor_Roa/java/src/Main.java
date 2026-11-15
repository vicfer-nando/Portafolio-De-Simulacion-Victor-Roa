import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.Arrays;
import java.util.Locale;

/** Calienta la JVM, mide repeticiones y exporta CSV sin dependencias externas. */
public final class Main {
    private static final int[] TAMANOS = {1000, 10000, 100000, 1000000};
    private static volatile long consumoCalentamiento;

    public static void main(String[] args) throws IOException {
        Locale.setDefault(Locale.ROOT);
        long semilla = 42;
        int repeticiones = 5, calentamientos = 5;
        Path salida = Path.of("resultados");
        try {
            for (int i = 0; i < args.length; i++) {
                String opcion = args[i];
                if (opcion.equals("--ayuda")) {
                    System.out.println("Main [--semilla 42] [--repeticiones 5] [--calentamientos 5] [--salida resultados]");
                    return;
                }
                if (i + 1 >= args.length) throw new IllegalArgumentException("Falta el valor de " + opcion);
                String valor = args[++i];
                switch (opcion) {
                    case "--semilla": semilla = Long.parseLong(valor); break;
                    case "--repeticiones": repeticiones = Integer.parseInt(valor); break;
                    case "--calentamientos": calentamientos = Integer.parseInt(valor); break;
                    case "--salida": salida = Path.of(valor); break;
                    default: throw new IllegalArgumentException("Opción desconocida: " + opcion);
                }
            }
            Generador.validarSemilla(semilla);
            if (repeticiones < 5 || calentamientos < 5) {
                throw new IllegalArgumentException("Se requieren al menos 5 repeticiones y 5 calentamientos.");
            }
        } catch (IllegalArgumentException error) {
            System.err.println("Error: " + error.getMessage());
            System.exit(2);
            return;
        }
        Files.createDirectories(salida);
        System.out.printf("Java %s: %d calentamientos de N=1000000%n", System.getProperty("java.version"), calentamientos);
        for (int i = 0; i < calentamientos; i++) {
            consumoCalentamiento = MonteCarlo.simular(1000000, semilla).dentro;
        }
        try (BufferedWriter resumen = escritor(salida.resolve("resultados_java.csv"));
             BufferedWriter mediciones = escritor(salida.resolve("mediciones_java.csv"));
             BufferedWriter secuencia = escritor(salida.resolve("secuencia_java.csv"))) {
            resumen.write("n,semilla,dentro,fuera,pi_estimado,error_absoluto,a,c,m,repeticiones,calentamientos,tiempo_promedio_ms,tiempo_mediana_ms,desviacion_ms\n");
            mediciones.write("repeticion,n,semilla,dentro,fuera,pi_estimado,error_absoluto,tiempo_ms\n");
            secuencia.write("indice,semilla,a,c,m,estado,uniforme\n");
            Generador generador = new Generador(semilla);
            for (int i = 1; i <= 20; i++) {
                long estado = generador.siguienteEstado();
                secuencia.write(i + "," + semilla + "," + Generador.A + "," + Generador.C + "," + Generador.M + "," + estado + "," + (estado / (double) Generador.M) + "\n");
            }
            System.out.printf("%10s %10s %10s %14s %14s %14s %14s%n", "N", "Dentro", "Fuera", "Pi estimado", "Error", "Media ms", "Mediana ms");
            for (int n : TAMANOS) {
                Resultado primero = null;
                double[] tiempos = new double[repeticiones];
                double suma = 0;
                for (int r = 0; r < repeticiones; r++) {
                    Resultado resultado = MonteCarlo.simular(n, semilla);
                    if (primero == null) primero = resultado;
                    if (resultado.dentro != primero.dentro) throw new IllegalStateException("Reproducibilidad incorrecta.");
                    tiempos[r] = resultado.tiempoMs;
                    suma += resultado.tiempoMs;
                    mediciones.write((r + 1) + "," + n + "," + semilla + "," + resultado.dentro + "," + resultado.fuera + "," + resultado.piEstimado + "," + resultado.errorAbsoluto + "," + resultado.tiempoMs + "\n");
                }
                double media = suma / repeticiones, cuadrados = 0;
                for (double t : tiempos) cuadrados += (t - media) * (t - media);
                double desviacion = Math.sqrt(cuadrados / (repeticiones - 1));
                Arrays.sort(tiempos);
                double mediana = repeticiones % 2 == 1 ? tiempos[repeticiones / 2]
                    : (tiempos[repeticiones / 2 - 1] + tiempos[repeticiones / 2]) / 2.0;
                resumen.write(n + "," + semilla + "," + primero.dentro + "," + primero.fuera + "," + primero.piEstimado + "," + primero.errorAbsoluto + "," + Generador.A + "," + Generador.C + "," + Generador.M + "," + repeticiones + "," + calentamientos + "," + media + "," + mediana + "," + desviacion + "\n");
                System.out.printf("%10d %10d %10d %14.10f %14.10f %14.6f %14.6f%n", n, primero.dentro, primero.fuera, primero.piEstimado, primero.errorAbsoluto, media, mediana);
            }
        }
        Files.writeString(salida.resolve("entorno_java.txt"),
            "Fecha UTC: " + Instant.now() + "\nJava: " + System.getProperty("java.runtime.version")
            + "\nVM: " + System.getProperty("java.vm.name") + "\nProveedor: " + System.getProperty("java.vendor")
            + "\nSO: " + System.getProperty("os.name") + " " + System.getProperty("os.version")
            + "\nArquitectura: " + System.getProperty("os.arch")
            + "\nProcesadores logicos: " + Runtime.getRuntime().availableProcessors()
            + "\nCalentamientos: " + calentamientos + "\nRepeticiones: " + repeticiones + "\n", StandardCharsets.UTF_8);
        System.out.println("Exportacion Java correcta.");
    }

    private static BufferedWriter escritor(Path ruta) throws IOException {
        return Files.newBufferedWriter(ruta, StandardCharsets.UTF_8);
    }
}
