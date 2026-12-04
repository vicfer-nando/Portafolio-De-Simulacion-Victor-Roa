import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Demostración matemática del ciclo principal y detección experimental acotada. */
public final class AnalisisPeriodo {
    private AnalisisPeriodo() { }
    public record HullDobell(List<Long> primos, boolean coprimos, boolean divisibilidad,
                             boolean multiploCuatro) {
        public boolean completo() { return coprimos && divisibilidad && multiploCuatro; }
    }
    public record Ciclo(List<Long> estados, int transitorio, long inicioCiclo, int longitudCiclo) { }

    private static long gcd(long x, long y) {
        while (y != 0) { long resto = x % y; x = y; y = resto; }
        return x;
    }

    public static HullDobell hullDobell(long a, long c, long m) {
        new GeneradorLCG(0, a, c, m);
        long resto = m;
        List<Long> primos = new ArrayList<>();
        for (long p = 2; p * p <= resto; p++) {
            if (resto % p == 0) {
                primos.add(p);
                while (resto % p == 0) resto /= p;
            }
        }
        if (resto > 1) primos.add(resto);
        boolean divisibilidad = true;
        for (long p : primos) if ((a - 1) % p != 0) divisibilidad = false;
        return new HullDobell(List.copyOf(primos), gcd(c, m) == 1, divisibilidad,
                              m % 4 != 0 || (a - 1) % 4 == 0);
    }

    public static Ciclo detectarCiclo(long a, long c, long m, long semilla) {
        if (m < 2 || m > 100_000)
            throw new IllegalArgumentException("La demostración admite solo módulos <= 100000");
        GeneradorLCG g = new GeneradorLCG(semilla, a, c, m);
        Map<Long, Integer> vistos = new HashMap<>();
        List<Long> estados = new ArrayList<>();
        long x = semilla;
        while (!vistos.containsKey(x)) {
            vistos.put(x, estados.size()); estados.add(x); x = g.siguienteEntero();
        }
        int inicio = vistos.get(x), longitud = estados.size() - inicio;
        estados.add(x);
        return new Ciclo(List.copyOf(estados), inicio, x, longitud);
    }

    public static String informe(Map<Long, long[]> experimentos) {
        long a = GeneradorLCG.A, c = GeneradorLCG.C, m = GeneradorLCG.M;
        HullDobell hd = hullDobell(a, c, m);
        StringBuilder b = new StringBuilder("Práctica N.º 05 - Análisis del período\n");
        b.append("a=").append(a).append("; c=").append(c).append("; m=").append(m).append('\n');
        b.append("Factores primos de m: ").append(hd.primos()).append('\n');
        b.append("gcd(c,m)=1: ").append(hd.coprimos()).append(" (c impar; m=2^32)\n");
        b.append("a-1=1664524 divisible por 2: ").append(hd.divisibilidad()).append('\n');
        b.append("a-1 divisible por 4: ").append(hd.multiploCuatro()).append('\n');
        b.append("Hull-Dobell: período teórico completo = ").append(m).append(" estados.\n");
        b.append("No se recorre el ciclo completo; la prueba es matemática.\n");
        for (var entrada : experimentos.entrySet()) {
            Set<Long> unicos = new HashSet<>();
            for (long x : entrada.getValue()) unicos.add(x);
            b.append("Semilla ").append(entrada.getKey()).append(": ").append(entrada.getValue().length)
             .append(" observaciones; repeticiones observadas=")
             .append(entrada.getValue().length - unicos.size()).append(".\n");
        }
        b.append("La ausencia de repeticiones en una muestra no demuestra el período.\n");
        b.append("Experimentos complementarios (se incluye X0 y la repetición final):\n");
        for (long[] p : new long[][]{{5, 1, 16, 0}, {2, 0, 16, 1}}) {
            Ciclo ciclo = detectarCiclo(p[0], p[1], p[2], p[3]);
            b.append("a=").append(p[0]).append("; c=").append(p[1]).append("; m=").append(p[2])
             .append("; semilla=").append(p[3]).append(": ").append(ciclo.estados()).append('\n');
            b.append("Transitorio=").append(ciclo.transitorio()).append("; inicio del ciclo=")
             .append(ciclo.inicioCiclo()).append("; longitud del ciclo=").append(ciclo.longitudCiclo()).append(".\n");
        }
        b.append("En el ejemplo inadecuado, 1,2,4,8 son transitorios y 0 es un punto fijo.\n");
        return b.toString();
    }
}
