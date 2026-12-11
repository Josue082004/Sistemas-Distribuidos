package ec.edu.unl.lms.bft.presentation;

import ec.edu.unl.lms.bft.application.MotorConsensoBFT;
import ec.edu.unl.lms.bft.application.ServicioEleccionBully;
import ec.edu.unl.lms.bft.domain.NodoMicroservicio;
import ec.edu.unl.lms.bft.domain.ResultadoEscenarioBFT;
import ec.edu.unl.lms.bft.domain.ResultadoRonda;
import ec.edu.unl.lms.bft.infrastructure.GeneradorGraficoBFT;
import ec.edu.unl.lms.bft.infrastructure.VerificadorSaludMicroservicios;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

public class AplicacionConsensoBFT {

    private static final String PROPUESTA_TRANSACCION = "Aprobar Transacción (Inscripción y Certificación en Plataforma LMS)";
    private static final int RONDAS_POR_ESCENARIO = 4;

    public static void main(String[] args) throws Exception {
        VerificadorSaludMicroservicios verificadorSalud = new VerificadorSaludMicroservicios();
        ServicioEleccionBully servicioBully = new ServicioEleccionBully();
        MotorConsensoBFT motorBFT = new MotorConsensoBFT(servicioBully);
        GeneradorGraficoBFT generadorGrafico = new GeneradorGraficoBFT();

        System.out.println("  PRÁCTICA 11: TOLERANCIA A FALLAS BIZANTINAS (BFT) - PROYECTO UNIDAD 1");

        // Parte 1 verificación de microservicios reales del proyecto
        List<NodoMicroservicio> clusterBase = crearClusterMicroservicios(0);
        System.out.println("\n[PARTE 1] Verificando disponibilidad de microservicios del proyecto:");
        verificadorSalud.verificarDisponibilidadReal(clusterBase);

        NodoMicroservicio coordinadorInicial = servicioBully.elegirCoordinadorActivo(clusterBase);
        System.out.println("Coordinador activo elegido (Bully): " + coordinadorInicial);

        // Partes 2, 3 y 4 evaluación comparativa con f = 0, f = 1 y f = 2 nodos bizantinos
        List<ResultadoEscenarioBFT> resultadosComparativos = new ArrayList<>();
        int[] escenariosBizantinos = {0, 1, 2};

        for (int f : escenariosBizantinos) {
            List<NodoMicroservicio> nodosEscenario = crearClusterMicroservicios(f);
            ResultadoEscenarioBFT resultado = motorBFT.ejecutarSimulacion(
                    nodosEscenario,
                    PROPUESTA_TRANSACCION,
                    RONDAS_POR_ESCENARIO
            );
            resultadosComparativos.add(resultado);
            imprimirDetalleEscenario(resultado);
        }

        imprimirTablaResumenParte4(resultadosComparativos);

        String rutaGrafico = "resultados_bft_lms.png";
        generadorGrafico.exportarComparativaPNG(resultadosComparativos, rutaGrafico);
        System.out.println("\nGráfico comparativo JFreeChart exportado en: " + rutaGrafico);
    }

    private static List<NodoMicroservicio> crearClusterMicroservicios(int cantidadBizantinos) {
        // Mapeo directo de los 4 microservicios principales del proyecto de Unidad 1
        List<NodoMicroservicio> nodos = Arrays.asList(
                new NodoMicroservicio(1, "ms-usuarios", "http://localhost:8081/actuator/health", true, false),
                new NodoMicroservicio(2, "ms-cursos", "http://localhost:8082/actuator/health", true, false),
                new NodoMicroservicio(3, "ms-evaluaciones", "http://localhost:8083/actuator/health", true, false),
                new NodoMicroservicio(4, "ms-certificados", "http://localhost:8084/health", true, false)
        );

        for (int i = 0; i < cantidadBizantinos && i < nodos.size(); i++) {
            nodos.get(i).setBizantino(true);
        }
        return nodos;
    }

    private static void imprimirDetalleEscenario(ResultadoEscenarioBFT res) {
        System.out.println("\n-------------------------------------------------------------------------");
        System.out.printf("ESCENARIO f = %d BIZANTINOS | N = %d NODOS | Cumple N >= 3f + 1: %s%n",
                res.getCantidadBizantinos(),
                res.getTotalNodosActivos(),
                res.isCumpleTeorema3f1() ? "SÍ" : "NO");
        System.out.println("Coordinador: " + res.getCoordinadorElegido());
        System.out.println("Propuesta  : " + PROPUESTA_TRANSACCION);
        System.out.println("-------------------------------------------------------------------------");

        for (ResultadoRonda ronda : res.getRondas()) {
            System.out.println("  Ronda #" + ronda.getNumeroRonda() + " -> " + ronda.getDecisionFinalSistema());
            ronda.getDetalleVotosRecibidosPorNodo().forEach((nodoId, detalle) ->
                    System.out.println("    Receptor P" + nodoId + ": " + detalle));
        }
    }

    private static void imprimirTablaResumenParte4(List<ResultadoEscenarioBFT> resultados) {
 
        System.out.println("  TABLA COMPARATIVA DE TOLERANCIA A FALLAS BIZANTINAS (PARTE 4)");
        System.out.printf("%-8s | %-12s | %-15s | %-18s | %-15s%n",
                "Nodos", "Bizantinos", "N >= 3f + 1", "Consensos Válidos", "Inconsistencias");
        System.out.println("-------------------------------------------------------------------------");

        for (ResultadoEscenarioBFT r : resultados) {
            System.out.printf("%-8d | %-12d | %-15s | %-18d | %-15d%n",
                    r.getTotalNodosActivos(),
                    r.getCantidadBizantinos(),
                    r.isCumpleTeorema3f1() ? "CUMPLE" : "NO CUMPLE",
                    r.contarRondasConConsenso(),
                    r.contarRondasInconsistentes());
        }
    }
}