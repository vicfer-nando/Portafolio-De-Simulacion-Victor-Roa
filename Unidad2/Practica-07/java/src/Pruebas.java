/** Pruebas deterministas de Java, ejecutables sin JUnit ni opciones especiales. */
public final class Pruebas {
    private static int comprobaciones = 0;
    private static void exigir(boolean condicion, String mensaje) {
        comprobaciones++;
        if (!condicion) throw new AssertionError(mensaje);
    }
    private static void invalido(Runnable accion) {
        boolean rechazo = false;
        try { accion.run(); } catch (IllegalArgumentException error) { rechazo = true; }
        exigir(rechazo, "Entrada inválida aceptada");
    }
    public static void main(String[] args) {
        long[] conocidos = {1083814273L, 378494188L, 2479403867L, 955863294L, 1613448261L};
        Generador g = new Generador(42);
        for (long esperado : conocidos) exigir(g.siguienteEstado() == esperado, "Estado LCG incorrecto");
        Generador g1 = new Generador(4294967295L), g2 = new Generador(4294967295L);
        boolean rango = true, reproducible = true;
        for (int i = 0; i < 10000; i++) {
            double u = g1.uniforme();
            rango &= u >= 0 && u < 1;
            reproducible &= u == g2.uniforme();
        }
        exigir(rango, "Uniforme fuera de rango");
        exigir(reproducible, "Secuencia no reproducible");
        exigir(new Generador(0).siguienteEstado() == Generador.C, "Semilla cero incorrecta");
        invalido(() -> new Generador(-1));
        invalido(() -> new Generador(Generador.M));
        invalido(() -> MonteCarlo.simular(0, 42));
        invalido(() -> MonteCarlo.simular(-1, 42));
        Resultado r = MonteCarlo.simular(1, 42);
        exigir(r.dentro == 1 && r.fuera == 0, "Clasificación del primer punto incorrecta");
        exigir(r.piEstimado == 4.0, "Fórmula de pi incorrecta");
        exigir(r.errorAbsoluto == Math.abs(Math.PI - 4), "Error absoluto incorrecto");
        Resultado a = MonteCarlo.simular(10000, 42), b = MonteCarlo.simular(10000, 42);
        exigir(a.dentro == b.dentro && a.piEstimado == b.piEstimado, "Simulación no reproducible");
        exigir(a.dentro + a.fuera == a.n && a.tiempoMs > 0, "Resultado inconsistente");
        System.out.println("Pruebas Java: " + comprobaciones + " comprobaciones correctas.");
    }
}
