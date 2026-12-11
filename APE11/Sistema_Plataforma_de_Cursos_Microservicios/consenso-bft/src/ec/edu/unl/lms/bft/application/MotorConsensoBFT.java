package ec.edu.unl.lms.bft.application;

import ec.edu.unl.lms.bft.domain.NodoMicroservicio;
import ec.edu.unl.lms.bft.domain.ResultadoEscenarioBFT;
import ec.edu.unl.lms.bft.domain.ResultadoRonda;
import ec.edu.unl.lms.bft.domain.Voto;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

public class MotorConsensoBFT {

    private final ServicioEleccionBully servicioBully;

    public MotorConsensoBFT(ServicioEleccionBully servicioBully) {
        this.servicioBully = servicioBully;
    }

    public boolean cumpleCondicionBizantina(int totalNodosActivos, int maxBizantinos) {
        return totalNodosActivos >= (3 * maxBizantinos + 1);
    }

    public ResultadoEscenarioBFT ejecutarSimulacion(List<NodoMicroservicio> nodos,
                                                    String propuesta,
                                                    int cantidadRondas) {
        List<NodoMicroservicio> activos = nodos.stream()
                .filter(NodoMicroservicio::isActivo)
                .collect(Collectors.toList());

        NodoMicroservicio coordinador = servicioBully.elegirCoordinadorActivo(activos);
        int cantidadBizantinos = (int) activos.stream().filter(NodoMicroservicio::isBizantino).count();
        boolean cumple3f1 = cumpleCondicionBizantina(activos.size(), cantidadBizantinos);

        List<ResultadoRonda> resultadosRondas = new ArrayList<>();

        for (int ronda = 1; ronda <= cantidadRondas; ronda++) {
            resultadosRondas.add(ejecutarRondaOral(ronda, propuesta, coordinador, activos));
        }

        return new ResultadoEscenarioBFT(
                activos.size(),
                cantidadBizantinos,
                cumple3f1,
                coordinador,
                resultadosRondas
        );
    }

    private ResultadoRonda ejecutarRondaOral(int ronda,
                                             String propuesta,
                                             NodoMicroservicio coordinador,
                                             List<NodoMicroservicio> activos) {
        Map<Integer, String> decisionPorNodoHonesto = new LinkedHashMap<>();
        Map<Integer, String> detalleVotosPorNodo = new LinkedHashMap<>();

        for (NodoMicroservicio receptor : activos) {
            int votosSi = 0;
            int votosNo = 0;
            List<String> registroMensajes = new ArrayList<>();

            // Fase 1 y 2 Difusion del coordinador e intercambio cruzado entre pares
            for (NodoMicroservicio emisor : activos) {
                Voto votoRecibido = emisor.emitirVotoPara(receptor.getId(), ronda, Voto.SI);
                if (votoRecibido == Voto.SI) {
                    votosSi++;
                } else {
                    votosNo++;
                }
                registroMensajes.add(String.format("P%d(%s)->%s",
                        emisor.getId(),
                        emisor.isBizantino() ? "B" : "H",
                        votoRecibido));
            }

            String decisionLocal = resolverMayoria(votosSi, votosNo);
            detalleVotosPorNodo.put(receptor.getId(),
                    String.format("%s => %s (SI=%d, NO=%d)", registroMensajes, decisionLocal, votosSi, votosNo));

            if (!receptor.isBizantino()) {
                decisionPorNodoHonesto.put(receptor.getId(), decisionLocal);
            }
        }

        Set<String> decisionesUnicasHonestos = new HashSet<>(decisionPorNodoHonesto.values());
        boolean consensoValido = decisionesUnicasHonestos.size() == 1
                && !decisionesUnicasHonestos.contains("EMPATE_SIN_CONSENSO");

        String decisionSistema = consensoValido
                ? decisionesUnicasHonestos.iterator().next()
                : "INCONSISTENCIA_DETECTADA";

        return new ResultadoRonda(
                ronda,
                propuesta,
                coordinador,
                decisionPorNodoHonesto,
                detalleVotosPorNodo,
                consensoValido,
                decisionSistema
        );
    }

    private String resolverMayoria(int votosSi, int votosNo) {
        if (votosSi > votosNo) {
            return "APROBADA (SI)";
        }
        if (votosNo > votosSi) {
            return "RECHAZADA (NO)";
        }
        return "EMPATE_SIN_CONSENSO";
    }
}