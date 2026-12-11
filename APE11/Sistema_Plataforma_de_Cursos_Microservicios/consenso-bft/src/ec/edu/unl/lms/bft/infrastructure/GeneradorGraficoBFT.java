package ec.edu.unl.lms.bft.infrastructure;

import ec.edu.unl.lms.bft.domain.ResultadoEscenarioBFT;
import java.awt.Color;
import java.io.File;
import java.io.IOException;
import java.util.List;
import org.jfree.chart.ChartFactory;
import org.jfree.chart.ChartUtils;
import org.jfree.chart.JFreeChart;
import org.jfree.chart.plot.CategoryPlot;
import org.jfree.chart.plot.PlotOrientation;
import org.jfree.chart.renderer.category.BarRenderer;
import org.jfree.data.category.DefaultCategoryDataset;

public class GeneradorGraficoBFT {

    public void exportarComparativaPNG(List<ResultadoEscenarioBFT> resultados, String rutaSalida) throws IOException {
        DefaultCategoryDataset dataset = new DefaultCategoryDataset();

        for (ResultadoEscenarioBFT res : resultados) {
            String categoria = String.format("f=%d bizantinos (N=%d)",
                    res.getCantidadBizantinos(), res.getTotalNodosActivos());
            dataset.addValue(res.contarRondasConConsenso(), "Rondas con Consenso Válido", categoria);
            dataset.addValue(res.contarRondasInconsistentes(), "Rondas con Inconsistencia", categoria);
        }

        JFreeChart chart = ChartFactory.createBarChart(
                "Evaluación BFT en Plataforma de Cursos (N >= 3f + 1)",
                "Configuración de Fallas Bizantinas",
                "Número de Rondas Ejecutadas",
                dataset,
                PlotOrientation.VERTICAL,
                true,
                true,
                false
        );

        CategoryPlot plot = chart.getCategoryPlot();
        plot.setBackgroundPaint(Color.WHITE);
        plot.setRangeGridlinePaint(Color.LIGHT_GRAY);

        BarRenderer renderer = (BarRenderer) plot.getRenderer();
        renderer.setSeriesPaint(0, new Color(34, 139, 34));
        renderer.setSeriesPaint(1, new Color(200, 40, 40));

        File archivo = new File(rutaSalida);
        ChartUtils.saveChartAsPNG(archivo, chart, 900, 520);
    }
}