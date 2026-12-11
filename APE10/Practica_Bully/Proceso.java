import java.util.List;

public class Proceso {
    private final int id;
    private boolean activo;
    private final List<String> logMensajes;
    private final int[] contadorMensajes;

    public Proceso(int id, boolean activo, List<String> logMensajes, int[] contadorMensajes) {
        this.id = id;
        this.activo = activo;
        this.logMensajes = logMensajes;
        this.contadorMensajes = contadorMensajes;
    }

    public int getId() {
        return id;
    }

    public boolean isActivo() {
        return activo;
    }

    public void setActivo(boolean activo) {
        this.activo = activo;
    }

    public void enviarMensaje(Proceso destino, String tipoMensaje) {
        if (!this.activo) {
            return;
        }
        contadorMensajes[0]++;
        String evento = String.format("[#%02d] P%d -> P%d : %s",
                contadorMensajes[0], this.id, destino.getId(), tipoMensaje);
        logMensajes.add(evento);
        System.out.println(evento);
    }

    public void anunciarCoordinador(List<Proceso> todosLosProcesos) {
        if (!this.activo) {
            return;
        }
        for (Proceso p : todosLosProcesos) {
            if (p.getId() != this.id && p.isActivo()) {
                contadorMensajes[0]++;
                String evento = String.format("[#%02d] P%d -> P%d : COORDINATOR (Nuevo líder: P%d)",
                        contadorMensajes[0], this.id, p.getId(), this.id);
                logMensajes.add(evento);
                System.out.println(evento);
            }
        }
    }
}