import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Font;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.geom.Line2D;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;
import java.util.Map;
import javax.imageio.ImageIO;

/** Renderizado PNG independiente con Graphics2D, apto para java.awt.headless. */
public final class Graficas {
    private Graficas() { }
    private static final Color AZUL = new Color(23, 107, 153), NARANJA = new Color(212, 102, 40);
    private static final int W = 1440, H = 900, L = 125, R = 65, T = 115, B = 165;

    private static final class Lienzo {
        final BufferedImage imagen = new BufferedImage(W, H, BufferedImage.TYPE_INT_RGB);
        final Graphics2D g = imagen.createGraphics();
        final double xmin, xmax, ymax;

        Lienzo(String titulo, String subtitulo, String ejeX, String ejeY,
               double xmin, double xmax, double ymax) {
            this.xmin = xmin; this.xmax = xmax; this.ymax = ymax;
            g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            g.setColor(Color.WHITE); g.fillRect(0, 0, W, H);
            g.setColor(new Color(32, 44, 55)); g.setFont(new Font("SansSerif", Font.BOLD, 28));
            centrar(titulo, W / 2, 44);
            g.setFont(new Font("SansSerif", Font.PLAIN, 20)); centrar(subtitulo, W / 2, 79);
            g.setFont(new Font("SansSerif", Font.PLAIN, 18));
            for (int i = 0; i <= 5; i++) {
                double y = ymax * i / 5;
                g.setColor(new Color(229, 234, 237));
                g.drawLine(L, py(y), W - R, py(y));
                g.setColor(Color.DARK_GRAY);
                g.drawString(String.format(Locale.ROOT, "%.2f", y), 62, py(y) + 6);
                double x = xmin + (xmax - xmin) * i / 5;
                centrar(String.format(Locale.ROOT, xmax > 1 ? "%.0f" : "%.1f", x), px(x), H - B + 30);
            }
            g.setColor(Color.DARK_GRAY); g.setStroke(new BasicStroke(1.5f));
            g.drawLine(L, T, L, H - B); g.drawLine(L, H - B, W - R, H - B);
            g.setFont(new Font("SansSerif", Font.PLAIN, 23)); centrar(ejeX, W / 2, H - B + 73);
            g.rotate(-Math.PI / 2); centrar(ejeY, -(T + H - B) / 2, 30); g.rotate(Math.PI / 2);
        }
        int px(double x) { return (int) Math.round(L + (x - xmin) / (xmax - xmin) * (W - L - R)); }
        int py(double y) { return (int) Math.round(H - B - y / ymax * (H - T - B)); }
        void centrar(String texto, int x, int y) { g.drawString(texto, x - g.getFontMetrics().stringWidth(texto) / 2, y); }
        void nota(String texto, int y) {
            g.setFont(new Font("SansSerif", Font.PLAIN, 19)); g.setColor(Color.DARK_GRAY); centrar(texto, W / 2, y);
        }
        void linea(double[] u, int k, Color color) {
            g.setClip(L, T, W - L - R + 1, H - T - B + 1);
            g.setColor(color); g.setStroke(new BasicStroke(1.6f));
            for (int i = 0; i < k; i++) {
                if (i > 0) g.draw(new Line2D.Double(px(i), py(u[i - 1]), px(i + 1), py(u[i])));
                g.fillOval(px(i + 1) - 2, py(u[i]) - 2, 4, 4);
            }
            g.setClip(null);
        }
        void guardar(Path destino) throws IOException {
            try {
                if (!ImageIO.write(imagen, "png", destino.toFile())) throw new IOException("No hay codificador PNG");
            } finally { g.dispose(); }
        }
    }

    public static void secuencia(double[] u, long semilla, Path salida) throws IOException {
        Files.createDirectories(salida);
        int k = Math.min(200, u.length);
        Lienzo sec = new Lienzo("Secuencia LCG · semilla " + semilla,
            "Primeras " + k + " de " + u.length + " observaciones", "Número de observación", "Valor normalizado U(n)",
            1, Math.max(2, k), 1);
        sec.linea(u, k, AZUL); sec.guardar(salida.resolve("secuencia.png"));

        int[] frecuencias = new int[20];
        for (double x : u) frecuencias[Math.min(19, (int) (x * 20))]++;
        double ymax = 1.25;
        for (int f : frecuencias) ymax = Math.max(ymax, (double) f / u.length * 20 * 1.15);
        Lienzo hist = new Lienzo("Histograma LCG · semilla " + semilla,
            "N = " + u.length + " · 20 intervalos uniformes", "Valor normalizado U(n)", "Densidad de probabilidad", 0, 1, ymax);
        hist.g.setColor(AZUL);
        for (int i = 0; i < 20; i++) {
            int x = hist.px(i / 20.0), y = hist.py((double) frecuencias[i] / u.length * 20);
            hist.g.fillRect(x + 1, y, hist.px((i + 1) / 20.0) - x - 2, hist.py(0) - y);
        }
        hist.g.setColor(NARANJA);
        hist.g.setStroke(new BasicStroke(3, BasicStroke.CAP_BUTT, BasicStroke.JOIN_MITER, 10, new float[]{9, 6}, 0));
        hist.g.drawLine(hist.px(0), hist.py(1), hist.px(1), hist.py(1));
        hist.nota("Azul: densidad experimental | Naranja discontinua: uniforme f(u) = 1", H - 35);
        hist.guardar(salida.resolve("histograma.png"));

        Lienzo dis = new Lienzo("Pares consecutivos · semilla " + semilla,
            (u.length - 1) + " pares de observaciones", "U(n)", "U(n+1)", 0, 1, 1);
        dis.g.setColor(new Color(23, 107, 153, 95));
        for (int i = 0; i < u.length - 1; i++) dis.g.fillOval(dis.px(u[i]) - 2, dis.py(u[i + 1]) - 2, 4, 4);
        dis.nota("La apariencia uniforme no demuestra independencia estadística.", H - 35);
        dis.guardar(salida.resolve("dispersion.png"));
    }

    public static void compararSemillas(Map<Long, double[]> experimentos, Path salida) throws IOException {
        int k = Math.min(80, experimentos.values().iterator().next().length);
        Lienzo grafica = new Lienzo("Comparación de semillas", "Primeras " + k + " observaciones",
            "Número de observación", "U(n)", 1, Math.max(2, k), 1);
        int indice = 0;
        StringBuilder leyenda = new StringBuilder();
        for (var entrada : experimentos.entrySet()) {
            grafica.linea(entrada.getValue(), k, indice == 0 ? AZUL : NARANJA);
            leyenda.append(indice++ == 0 ? "Azul: semilla " : " | Naranja: semilla ").append(entrada.getKey());
        }
        grafica.nota(leyenda.toString(), H - 35);
        grafica.guardar(salida.resolve("comparacion_semillas.png"));
    }
}
