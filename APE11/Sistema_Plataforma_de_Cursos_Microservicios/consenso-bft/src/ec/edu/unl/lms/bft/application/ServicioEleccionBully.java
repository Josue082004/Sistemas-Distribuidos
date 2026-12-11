package ec.edu.unl.lms.bft.application;

import ec.edu.unl.lms.bft.domain.NodoMicroservicio;
import java.util.Comparator;
import java.util.List;

public class ServicioEleccionBully {

    public NodoMicroservicio elegirCoordinadorActivo(List<NodoMicroservicio> nodos) {
        return nodos.stream()
                .filter(NodoMicroservicio::isActivo)
                .max(Comparator.comparingInt(NodoMicroservicio::getId))
                .orElseThrow(() -> new IllegalStateException("No existen nodos activos para elegir coordinador."));
    }
}