package ec.edu.unl.lms.bft.infrastructure;

import ec.edu.unl.lms.bft.domain.NodoMicroservicio;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.List;

public class VerificadorSaludMicroservicios {
    private final HttpClient httpClient;

    public VerificadorSaludMicroservicios() {
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(2))
                .build();
    }

    public void verificarDisponibilidadReal(List<NodoMicroservicio> nodos) {
        for (NodoMicroservicio nodo : nodos) {
            boolean responde = consultarEndpoint(nodo.getEndpointSalud());
            System.out.printf("  [HealthCheck] %-22s (%s) -> %s%n",
                    nodo.getNombreServicio(),
                    nodo.getEndpointSalud(),
                    responde ? "EN LÍNEA" : "SIN RESPUESTA HTTP (simulado activo para prueba BFT)");
        }
    }

    private boolean consultarEndpoint(String url) {
        try {
            HttpRequest request = HttpRequest.newBuilder()
                    .uri(URI.create(url))
                    .timeout(Duration.ofSeconds(2))
                    .GET()
                    .build();
            HttpResponse<Void> response = httpClient.send(request, HttpResponse.BodyHandlers.discarding());
            return response.statusCode() >= 200 && response.statusCode() < 500;
        } catch (Exception e) {
            return false;
        }
    }
}