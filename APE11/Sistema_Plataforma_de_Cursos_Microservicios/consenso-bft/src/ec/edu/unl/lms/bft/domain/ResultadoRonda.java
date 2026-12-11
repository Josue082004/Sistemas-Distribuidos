package ec.edu.unl.lms.bft.domain;

import java.util.Collections;
import java.util.Map;

public class ResultadoRonda {
    private final int numeroRonda;
    private final String propuesta;
    private final NodoMicroservicio coordinador;
    private final Map<Integer, String> decisionPorNodoHonesto;
    private final Map<Integer, String> detalleVotosRecibidosPorNodo;
    private final boolean consensoAlcanzado;
    private final String decisionFinalSistema;

    public ResultadoRonda(int numeroRonda,
                          String propuesta,
                          NodoMicroservicio coordinador,
                          Map<Integer, String> decisionPorNodoHonesto,
                          Map<Integer, String> detalleVotosRecibidosPorNodo,
                          boolean consensoAlcanzado,
                          String decisionFinalSistema) {
        this.numeroRonda = numeroRonda;
        this.propuesta = propuesta;
        this.coordinador = coordinador;
        this.decisionPorNodoHonesto = Collections.unmodifiableMap(decisionPorNodoHonesto);
        this.detalleVotosRecibidosPorNodo = Collections.unmodifiableMap(detalleVotosRecibidosPorNodo);
        this.consensoAlcanzado = consensoAlcanzado;
        this.decisionFinalSistema = decisionFinalSistema;
    }

    public int getNumeroRonda() {
        return numeroRonda;
    }

    public String getPropuesta() {
        return propuesta;
    }

    public NodoMicroservicio getCoordinador() {
        return coordinador;
    }

    public Map<Integer, String> getDecisionPorNodoHonesto() {
        return decisionPorNodoHonesto;
    }

    public Map<Integer, String> getDetalleVotosRecibidosPorNodo() {
        return detalleVotosRecibidosPorNodo;
    }

    public boolean isConsensoAlcanzado() {
        return consensoAlcanzado;
    }

    public String getDecisionFinalSistema() {
        return decisionFinalSistema;
    }
}