/** Resultado inmutable de una sola repetición. */
public final class Resultado {
    public final int n;
    public final long semilla, dentro, fuera;
    public final double piEstimado, errorAbsoluto, tiempoMs;

    public Resultado(int n, long semilla, long dentro, double piEstimado, double tiempoMs) {
        this.n = n;
        this.semilla = semilla;
        this.dentro = dentro;
        this.fuera = n - dentro;
        this.piEstimado = piEstimado;
        this.errorAbsoluto = Math.abs(Math.PI - piEstimado);
        this.tiempoMs = tiempoMs;
    }
}
