/** Generador explícito con operaciones long comprobadas y estado reproducible. */
public final class GeneradorLCG {
    public static final long A = 1664525L, C = 1013904223L, M = 1L << 32;
    public static final int MAX_N = 1_000_000;
    private final long a, c, m, semilla;
    private long estado;

    public GeneradorLCG(long semilla) { this(semilla, A, C, M); }

    public GeneradorLCG(long semilla, long a, long c, long m) {
        if (m < 2 || m > M || a < 0 || a >= m || c < 0 || c >= m)
            throw new IllegalArgumentException("Se exige 2 <= m <= 2^32 y 0 <= a,c < m");
        if (semilla < 0 || semilla >= m)
            throw new IllegalArgumentException("La semilla debe cumplir 0 <= semilla < m");
        try {
            Math.addExact(Math.multiplyExact(a, m - 1), c);
        } catch (ArithmeticException e) {
            throw new IllegalArgumentException("La configuración excede el long con signo", e);
        }
        this.a = a; this.c = c; this.m = m; this.semilla = semilla;
        reiniciar();
    }

    public void reiniciar() { estado = semilla; }

    public long siguienteEntero() {
        estado = (a * estado + c) % m;
        return estado;
    }

    /** Avanza el estado; la conversión explícita evita la división entera. */
    public double siguienteNormalizado() { return (double) siguienteEntero() / m; }

    public static void validarCantidad(int n) {
        if (n < 1 || n > MAX_N)
            throw new IllegalArgumentException("La cantidad debe estar entre 1 y " + MAX_N);
    }

    public long[] generar(int n) {
        validarCantidad(n);
        long[] estados = new long[n];
        for (int i = 0; i < n; i++) estados[i] = siguienteEntero();
        return estados;
    }

    public double[] normalizar(long[] estados) {
        double[] valores = new double[estados.length];
        for (int i = 0; i < estados.length; i++) valores[i] = (double) estados[i] / m;
        return valores;
    }
}
