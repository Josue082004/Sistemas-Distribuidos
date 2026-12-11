package ec.edu.unl.lms.bft.domain;

public class NodoMicroservicio {
    private final int id;
    private final String nombreServicio;
    private final String endpointSalud;
    private boolean activo;
    private boolean bizantino;

    public NodoMicroservicio(int id, String nombreServicio, String endpointSalud, boolean activo, boolean bizantino) {
        this.id = id;
        this.nombreServicio = nombreServicio;
        this.endpointSalud = endpointSalud;
        this.activo = activo;
        this.bizantino = bizantino;
    }

    public int getId() {
        return id;
    }

    public String getNombreServicio() {
        return nombreServicio;
    }

    public String getEndpointSalud() {
        return endpointSalud;
    }

    public boolean isActivo() {
        return activo;
    }

    public void setActivo(boolean activo) {
        this.activo = activo;
    }

    public boolean isBizantino() {
        return bizantino;
    }

    public void setBizantino(boolean bizantino) {
        this.bizantino = bizantino;
    }

    public Voto emitirVotoPara(int receptorId, int ronda, Voto votoHonestoBase) {
        if (!bizantino) {
            return votoHonestoBase;
        }
        return ((receptorId + ronda) % 2 == 0) ? Voto.SI : Voto.NO;
    }

    @Override
    public String toString() {
        return String.format("P%d (%s) [%s | %s]",
                id,
                nombreServicio,
                activo ? "ACTIVO" : "CAIDO",
                bizantino ? "BIZANTINO" : "HONESTO");
    }
}