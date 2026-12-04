import java.util.LinkedHashMap;
import java.util.Map;

/** Momentos poblacionales en dos pasadas y correlación de Pearson de rezago 1. */
public final class Estadisticas {
    private Estadisticas() { }

    /** Suma compensada para reducir la acumulación de error de redondeo. */
    private static final class Suma {
        private double valor, correccion;
        void agregar(double x) {
            double y = x - correccion;
            double temporal = valor + y;
            correccion = (temporal - valor) - y;
            valor = temporal;
        }
    }

    public static Map<String, Double> calcular(double[] u) {
        if (u.length == 0) throw new IllegalArgumentException("La secuencia no puede estar vacía");
        Suma total = new Suma();
        double minimo = Double.POSITIVE_INFINITY, maximo = Double.NEGATIVE_INFINITY;
        for (double x : u) {
            if (!Double.isFinite(x)) throw new IllegalArgumentException("Se requieren valores finitos");
            total.agregar(x); minimo = Math.min(minimo, x); maximo = Math.max(maximo, x);
        }
        int n = u.length;
        double media = total.valor / n;
        Suma cuadrados = new Suma();
        for (double x : u) cuadrados.agregar((x - media) * (x - media));
        double varianza = cuadrados.valor / n;
        Double correlacion = null;
        if (n >= 3) {
            Suma izquierda = new Suma(), derecha = new Suma();
            for (int i = 0; i < n - 1; i++) { izquierda.agregar(u[i]); derecha.agregar(u[i + 1]); }
            double mx = izquierda.valor / (n - 1), my = derecha.valor / (n - 1);
            Suma sx = new Suma(), sy = new Suma(), xy = new Suma();
            for (int i = 0; i < n - 1; i++) {
                double x = u[i] - mx, y = u[i + 1] - my;
                sx.agregar(x * x); sy.agregar(y * y); xy.agregar(x * y);
            }
            if (sx.valor > 0 && sy.valor > 0) correlacion = xy.valor / Math.sqrt(sx.valor * sy.valor);
        }
        Map<String, Double> resultado = new LinkedHashMap<>();
        resultado.put("cantidad", (double) n); resultado.put("minimo", minimo);
        resultado.put("maximo", maximo); resultado.put("media", media);
        resultado.put("varianza", varianza); resultado.put("desviacion", Math.sqrt(varianza));
        resultado.put("error_media_pct", Math.abs(media - .5) / .5 * 100);
        resultado.put("error_varianza_pct", Math.abs(varianza - 1.0 / 12) / (1.0 / 12) * 100);
        resultado.put("correlacion", correlacion);
        return resultado;
    }
}
