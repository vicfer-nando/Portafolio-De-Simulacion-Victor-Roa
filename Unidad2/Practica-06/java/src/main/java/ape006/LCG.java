package ape006;

/** Recurrencia entera compartida por generación y Monte Carlo. */
public final class LCG {
    public record Parametros(long semilla, long a, long c, long m) {
        public Parametros {
            if (m < 2 || m > (1L << 53)) {
                throw new IllegalArgumentException("El módulo debe estar entre 2 y 2^53");
            }
            if (semilla < 0 || semilla >= m || a < 0 || a >= m || c < 0 || c >= m) {
                throw new IllegalArgumentException("Semilla, a y c deben pertenecer a [0, m)");
            }
            // Verificar antes de multiplicar: el peor estado posible es m-1.
            if (a > (Long.MAX_VALUE - c) / (m - 1)) {
                throw new IllegalArgumentException("a*(m-1)+c excede long");
            }
        }
    }

    public static final Parametros PRINCIPAL = new Parametros(42, 1664525, 1013904223, 4294967296L);
    public static final Parametros DEFICIENTE = new Parametros(1, 1, 0, 16);
    private final Parametros parametros;
    private long estado;

    public LCG(Parametros parametros) {
        this.parametros = parametros;
        this.estado = parametros.semilla();
    }

    public long siguienteEstado() {
        estado = (parametros.a() * estado + parametros.c()) % parametros.m();
        return estado;
    }

    public double siguienteUniforme() {
        return siguienteEstado() / (double) parametros.m();
    }

    public static void validarCantidad(int n) {
        if (n <= 0) throw new IllegalArgumentException("N debe ser positivo");
    }
}
