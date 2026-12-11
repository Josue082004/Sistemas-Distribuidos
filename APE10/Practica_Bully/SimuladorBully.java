import java.util.ArrayList;
import java.util.List;

public class SimuladorBully {

    private static Proceso ejecutarEleccion(Proceso iniciador, List<Proceso> procesos, boolean imprimirDetalle) {
        boolean algunSuperiorActivo = false;

        for (Proceso candidato : procesos) {
            if (candidato.getId() > iniciador.getId()) {
                iniciador.enviarMensaje(candidato, "ELECTION");
                if (candidato.isActivo()) {
                    algunSuperiorActivo = true;
                    candidato.enviarMensaje(iniciador, "OK");
                }
            }
        }

        if (!algunSuperiorActivo) {
            iniciador.anunciarCoordinador(procesos);
            return iniciador;
        }

        Proceso siguienteMayor = null;
        for (Proceso p : procesos) {
            if (p.isActivo() && p.getId() > iniciador.getId()) {
                if (siguienteMayor == null || p.getId() > siguienteMayor.getId()) {
                    siguienteMayor = p;
                }
            }
        }
        return ejecutarEleccion(siguienteMayor, procesos, imprimirDetalle);
    }

    public static ResultadoSimulacion simularEscenario(int totalProcesos, int coordinadorInicialId, int detectorFallaId, boolean mostrarLog) {
        List<String> logMensajes = new ArrayList<>();
        int[] contadorMensajes = {0};
        List<Proceso> procesos = new ArrayList<>();

        for (int i = 1; i <= totalProcesos; i++) {
            procesos.add(new Proceso(i, true, logMensajes, contadorMensajes));
        }

        Proceso coordinadorActual = procesos.get(coordinadorInicialId - 1);
        coordinadorActual.setActivo(false);

        Proceso detector = procesos.get(detectorFallaId - 1);

        long inicioNs = System.nanoTime();
        Proceso nuevoCoordinador = ejecutarEleccion(detector, procesos, mostrarLog);
        long duracionNs = System.nanoTime() - inicioNs;
        double duracionMs = duracionNs / 1_000_000.0;

        if (!mostrarLog) {
            // Si no se quiere saturar la consola en pruebas comparativas, ya quedó registrado en logMensajes
        }

        return new ResultadoSimulacion(
                totalProcesos,
                coordinadorInicialId,
                detectorFallaId,
                nuevoCoordinador.getId(),
                contadorMensajes[0],
                duracionMs
        );
    }

    public static void main(String[] args) {
        System.out.println("==========================================================");
        System.out.println("  SIMULACIÓN DETALLADA: CLÚSTER DE 20 NODOS (P1 a P20)");
        System.out.println("==========================================================");
        System.out.println("Estado inicial: P20 es el coordinador. P20 falla y P2 detecta la caída.\n");

        ResultadoSimulacion res20 = simularEscenario(20, 20, 2, true);

        System.out.println("\n=== RESUMEN ESCENARIO 20 NODOS ===");
        System.out.println("Total de procesos          : " + res20.totalProcesos);
        System.out.println("Coordinador caído          : P" + res20.coordinadorCaido);
        System.out.println("Proceso detector           : P" + res20.detectorFalla);
        System.out.println("Nuevo coordinador electo   : P" + res20.nuevoCoordinador);
        System.out.println("Total mensajes generados   : " + res20.totalMensajes);
        System.out.printf("Tiempo de convergencia     : %.4f ms%n", res20.tiempoMs);

        System.out.println("\n==========================================================");
        System.out.println("  TABLA COMPARATIVA DE ESCALABILIDAD (PARTE 4)");
        System.out.println("==========================================================");
        System.out.printf("%-10s | %-12s | %-15s | %-15s%n", "Nodos (N)", "Nuevo Líder", "Total Mensajes", "Tiempo (ms)");
        System.out.println("----------------------------------------------------------");

        int[] tamanos = {5, 10, 20};
        for (int n : tamanos) {
            // Redirigimos temporalmente la salida estándar para no repetir cientos de líneas en la tabla
            java.io.PrintStream salidaOriginal = System.out;
            System.setOut(new java.io.PrintStream(java.io.OutputStream.nullOutputStream()));
            ResultadoSimulacion r = simularEscenario(n, n, 2, false);
            System.setOut(salidaOriginal);

            System.out.printf("%-10d | P%-11d | %-15d | %.4f ms%n",
                    r.totalProcesos, r.nuevoCoordinador, r.totalMensajes, r.tiempoMs);
        }
    }

    static class ResultadoSimulacion {
        int totalProcesos;
        int coordinadorCaido;
        int detectorFalla;
        int nuevoCoordinador;
        int totalMensajes;
        double tiempoMs;

        ResultadoSimulacion(int totalProcesos, int coordinadorCaido, int detectorFalla, int nuevoCoordinador, int totalMensajes, double tiempoMs) {
            this.totalProcesos = totalProcesos;
            this.coordinadorCaido = coordinadorCaido;
            this.detectorFalla = detectorFalla;
            this.nuevoCoordinador = nuevoCoordinador;
            this.totalMensajes = totalMensajes;
            this.tiempoMs = tiempoMs;
        }
    }
}