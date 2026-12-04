import java.awt.image.BufferedImage;
import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;
import javax.imageio.ImageIO;

/** Pruebas sin frameworks; un fallo lanza AssertionError y termina con código no cero. */
public final class PruebasLCG {
    private static int comprobaciones;
    private static void comprobar(boolean condicion, String mensaje) {
        comprobaciones++;
        if (!condicion) throw new AssertionError(mensaje);
    }
    private static void rechazar(Runnable accion) {
        boolean fallo = false;
        try { accion.run(); } catch (IllegalArgumentException e) { fallo = true; }
        comprobar(fallo, "Se aceptó un parámetro inválido");
    }
    private static void cerca(double actual, double esperado, String mensaje) {
        comprobar(Math.abs(actual - esperado) < 1e-12, mensaje);
    }

    public static void main(String[] args) throws Exception {
        Locale.setDefault(Locale.GERMANY); // Los CSV deben seguir usando el punto decimal.
        long[] referencia = {87628868L, 71072467L, 2332836374L, 2726892157L, 3908547000L};
        comprobar(Arrays.equals(new GeneradorLCG(12345).generar(5), referencia), "Referencia incorrecta");
        for (long semilla : new long[]{12345, 54321}) {
            GeneradorLCG g = new GeneradorLCG(semilla);
            long[] estados = g.generar(10000);
            comprobar(estados.length == 10000, "Cantidad incorrecta");
            Set<Long> unicos = new HashSet<>();
            BigInteger previo = BigInteger.valueOf(semilla);
            for (long x : estados) {
                previo = previo.multiply(BigInteger.valueOf(GeneradorLCG.A))
                    .add(BigInteger.valueOf(GeneradorLCG.C)).mod(BigInteger.valueOf(GeneradorLCG.M));
                comprobar(x == previo.longValueExact(), "Fórmula o desbordamiento incorrectos");
                comprobar(x >= 0 && x < GeneradorLCG.M, "Estado fuera de rango");
                double u = (double) x / GeneradorLCG.M;
                comprobar(u >= 0 && u < 1, "Normalizado fuera de rango");
                unicos.add(x);
            }
            comprobar(unicos.size() == 10000, "Repetición inesperada");
            comprobar(Arrays.equals(estados, new GeneradorLCG(semilla).generar(10000)), "Reproducibilidad");
            g.reiniciar(); comprobar(Arrays.equals(estados, g.generar(10000)), "Reinicio");
            g.reiniciar(); comprobar(g.siguienteNormalizado() == (double) estados[0] / GeneradorLCG.M, "Normalización");
        }
        comprobar(!Arrays.equals(new GeneradorLCG(12345).generar(10000),
                                 new GeneradorLCG(54321).generar(10000)), "Cambio de semilla");
        long maximo = Math.addExact(Math.multiplyExact(GeneradorLCG.A, GeneradorLCG.M - 1), GeneradorLCG.C);
        comprobar(maximo < Long.MAX_VALUE, "Límite de seguridad");
        GeneradorLCG extremo = new GeneradorLCG(GeneradorLCG.M - 1);
        comprobar(extremo.siguienteEntero() == maximo % GeneradorLCG.M, "Estado extremo");
        GeneradorLCG pequeno = new GeneradorLCG(0, 5, 1, 16);
        comprobar(pequeno.normalizar(new long[]{1, 15})[1] == 15.0 / 16, "Normalización con módulo configurable");
        rechazar(() -> new GeneradorLCG(-1)); rechazar(() -> new GeneradorLCG(GeneradorLCG.M));
        rechazar(() -> new GeneradorLCG(0, -1, 0, 16)); rechazar(() -> new GeneradorLCG(0, 16, 0, 16));
        rechazar(() -> new GeneradorLCG(0, 5, -1, 16)); rechazar(() -> new GeneradorLCG(0, 5, 16, 16));
        rechazar(() -> new GeneradorLCG(0, 0, 0, 1));
        rechazar(() -> new GeneradorLCG(0, 0, 0, GeneradorLCG.M + 1));
        rechazar(() -> new GeneradorLCG(0, GeneradorLCG.M - 1, 0, GeneradorLCG.M));
        for (int n : new int[]{0, -1, 1_000_001}) rechazar(() -> new GeneradorLCG(0).generar(n));
        var r = Estadisticas.calcular(new double[]{0, .25, .5, .75});
        cerca(r.get("cantidad"), 4, "Cantidad estadística"); cerca(r.get("minimo"), 0, "Mínimo");
        cerca(r.get("maximo"), .75, "Máximo"); cerca(r.get("media"), .375, "Media");
        cerca(r.get("varianza"), .078125, "Varianza poblacional");
        cerca(r.get("desviacion"), Math.sqrt(.078125), "Desviación");
        cerca(r.get("error_media_pct"), 25, "Error media"); cerca(r.get("error_varianza_pct"), 6.25, "Error varianza");
        cerca(r.get("correlacion"), 1, "Correlación");
        comprobar(Estadisticas.calcular(new double[]{.2}).get("correlacion") == null, "Correlación indefinida");
        comprobar(Estadisticas.calcular(new double[]{.2, .2, .2}).get("correlacion") == null, "Varianza cero");
        rechazar(() -> Estadisticas.calcular(new double[]{}));
        rechazar(() -> Estadisticas.calcular(new double[]{Double.NaN}));
        rechazar(() -> Estadisticas.calcular(new double[]{Double.POSITIVE_INFINITY}));
        comprobar(AnalisisPeriodo.hullDobell(GeneradorLCG.A, GeneradorLCG.C, GeneradorLCG.M).completo(), "Hull-Dobell");
        comprobar(AnalisisPeriodo.hullDobell(5, 1, 16).completo(), "Hull-Dobell pequeño");
        comprobar(!AnalisisPeriodo.hullDobell(2, 0, 16).completo(), "Hull-Dobell inadecuado");
        var bueno = AnalisisPeriodo.detectarCiclo(5, 1, 16, 0);
        comprobar(bueno.longitudCiclo() == 16 && bueno.transitorio() == 0 && bueno.estados().size() == 17, "Ciclo pequeño");
        var malo = AnalisisPeriodo.detectarCiclo(2, 0, 16, 1);
        comprobar(malo.transitorio() == 4 && malo.inicioCiclo() == 0 && malo.longitudCiclo() == 1, "Transitorio y ciclo");
        rechazar(() -> AnalisisPeriodo.detectarCiclo(GeneradorLCG.A, GeneradorLCG.C, GeneradorLCG.M, 0));
        Path temporal = Files.createTempDirectory("practica05-java-");
        try {
            Path salida = temporal.resolve("salida nueva");
            Main.ejecutar(12345, 54321, 10000, salida);
            for (long semilla : new long[]{12345, 54321}) {
                var filas = Files.readAllLines(salida.resolve("secuencia_semilla_" + semilla + ".csv"), StandardCharsets.UTF_8);
                comprobar(filas.size() == 10001 && filas.get(0).equals("observacion,x,u"), "CSV incorrecto");
                comprobar(filas.get(1).split(",").length == 3, "Separador decimal regional");
                double u = Double.parseDouble(filas.get(1).split(",")[2]);
                comprobar(u >= 0 && u < 1, "CSV normalizado");
            }
            for (String nombre : new String[]{"secuencia.png", "histograma.png", "dispersion.png", "comparacion_semillas.png",
                "semilla_54321/secuencia.png", "semilla_54321/histograma.png", "semilla_54321/dispersion.png"}) {
                BufferedImage imagen = ImageIO.read(salida.resolve(nombre).toFile());
                comprobar(imagen != null && imagen.getWidth() >= 1000 && imagen.getHeight() >= 800, "PNG inválido");
            }
            comprobar(Files.isRegularFile(salida.resolve("analisis_periodo.txt")), "Informe ausente");
        } finally {
            try (var rutas = Files.walk(temporal)) {
                for (Path ruta : rutas.sorted(java.util.Comparator.reverseOrder()).toList()) Files.delete(ruta);
            }
        }
        System.out.println("Pruebas Java correctas: " + comprobaciones + " comprobaciones explícitas.");
    }
}
