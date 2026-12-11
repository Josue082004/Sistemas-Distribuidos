package ec.edu.unl.lms.bft.domain;

import java.util.Collections;
import java.util.List;

public class ResultadoEscenarioBFT {
    private final int totalNodosActivos;
    private final int cantidadBizantinos;
    private final boolean cumpleTeorema3f1;
    private final NodoMicroservicio coordinadorElegido;
    private final List<ResultadoRonda> rondas;

    public ResultadoEscenarioBFT(int totalNodosActivos,
                                 int cantidadBizantinos,
                                 boolean cumpleTeorema3f1,
                                 NodoMicroservicio coordinadorElegido,
                                 List<ResultadoRonda> rondas) {
        this.totalNodosActivos = totalNodosActivos;
        this.cantidadBizantinos = cantidadBizantinos;
        this.cumpleTeorema3f1 = cumpleTeorema3f1;
        this.coordinadorElegido = coordinadorElegido;
        this.rondas = Collections.unmodifiableList(rondas);
    }

    public int getTotalNodosActivos() {
        return totalNodosActivos;
    }

    public int getCantidadBizantinos() {
        return cantidadBizantinos;
    }

    public boolean isCumpleTeorema3f1() {
        return cumpleTeorema3f1;
    }

    public NodoMicroservicio getCoordinadorElegido() {
        return coordinadorElegido;
    }

    public List<ResultadoRonda> getRondas() {
        return rondas;
    }

    public long contarRondasConConsenso() {
        return rondas.stream().filter(ResultadoRonda::isConsensoAlcanzado).count();
    }

    public long contarRondasInconsistentes() {
        return rondas.stream().filter(r -> !r.isConsensoAlcanzado()).count();
    }
}