/** LCG explícito; los productos máximos son menores que 2^63-1. */
public final class Generador {
    public static final long A = 1664525L;
    public static final long C = 1013904223L;
    public static final long M = 4294967296L;
    private long estado;

    public static void validarSemilla(long semilla) {
        if (semilla < 0 || semilla >= M) {
            throw new IllegalArgumentException("Semilla fuera del intervalo [0, 2^32).");
        }
    }

    public Generador(long semilla) {
        validarSemilla(semilla);
        estado = semilla;
    }

    public long siguienteEstado() {
        estado = (A * estado + C) % M;
        return estado;
    }

    public double uniforme() {
        return siguienteEstado() / (double) M;
    }
}
