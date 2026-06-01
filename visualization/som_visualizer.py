"""Visualizaciones compatibles con Kivy para Android."""

from io import BytesIO
from typing import List, Optional, Tuple

import numpy as np
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.uix.widget import Widget

from utils.constants import CLUSTER_COLORS, COLOR_BACKGROUND, COLOR_TEXT, COLOR_ACCENT


class SOMVisualizer:
    """
    Genera texturas/imágenes para widgets Kivy.

    Usa matplotlib en backend Agg (sin GUI) → compatible con Buildozer.
    """

    def __init__(self):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        self.plt = plt

    def render_u_matrix(self, u_matrix: np.ndarray, dpi: int = 100) -> bytes:
        """Heatmap de la matriz-U (clusters del SOM)."""
        fig, ax = self.plt.subplots(figsize=(5, 4), facecolor="#12162a")
        im = ax.imshow(u_matrix, cmap="viridis", interpolation="nearest")
        ax.set_title("Matriz-U (Distancia entre neuronas)", color="white", fontsize=10)
        ax.tick_params(colors="white", labelsize=8)
        self.plt.colorbar(im, ax=ax, fraction=0.046)
        fig.patch.set_facecolor("#12162a")
        return self._fig_to_bytes(fig, dpi)

    def render_hit_map(self, hit_map: np.ndarray, dpi: int = 100) -> bytes:
        """Mapa de frecuencia de documentos por neurona."""
        fig, ax = self.plt.subplots(figsize=(5, 4), facecolor="#12162a")
        im = ax.imshow(hit_map, cmap="hot", interpolation="nearest")
        ax.set_title("Mapa de Hits (Documentos por neurona)", color="white", fontsize=10)
        ax.tick_params(colors="white", labelsize=8)
        self.plt.colorbar(im, ax=ax, fraction=0.046)
        fig.patch.set_facecolor("#12162a")
        return self._fig_to_bytes(fig, dpi)

    def render_cluster_map(
        self,
        rows: int,
        cols: int,
        neuron_clusters: np.ndarray,
        bmu_positions: List[Tuple[int, int]],
        dpi: int = 100,
    ) -> bytes:
        """Mapa SOM coloreado por clusters con puntos de documentos."""
        grid = neuron_clusters.astype(float) + 1

        fig, ax = self.plt.subplots(figsize=(5, 4), facecolor="#12162a")
        ax.imshow(grid, cmap="tab10", interpolation="nearest", alpha=0.6)

        if bmu_positions:
            xs = [p[1] + 0.5 for p in bmu_positions]
            ys = [p[0] + 0.5 for p in bmu_positions]
            ax.scatter(xs, ys, c="white", s=30, edgecolors="black", linewidths=0.5, zorder=5)

        ax.set_title("Mapa SOM — Clusters", color="white", fontsize=10)
        ax.tick_params(colors="white", labelsize=8)
        fig.patch.set_facecolor("#12162a")
        return self._fig_to_bytes(fig, dpi)

    def render_convergence(self, history: List[float], dpi: int = 100) -> bytes:
        """Gráfico de convergencia (error de cuantización vs iteración)."""
        fig, ax = self.plt.subplots(figsize=(5, 3), facecolor="#12162a")
        ax.plot(history, color="#2ecc71", linewidth=1.5)
        ax.set_title("Convergencia del SOM", color="white", fontsize=10)
        ax.set_xlabel("Iteración", color="white", fontsize=8)
        ax.set_ylabel("Error de cuantización", color="white", fontsize=8)
        ax.tick_params(colors="white", labelsize=8)
        ax.grid(True, alpha=0.2)
        fig.patch.set_facecolor("#12162a")
        return self._fig_to_bytes(fig, dpi)

    def render_similarity_heatmap(
        self,
        vectors: np.ndarray,
        labels: List[str],
        dpi: int = 100,
    ) -> bytes:
        """Heatmap de similitud coseno entre documentos."""
        n = len(vectors)
        sim_matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                ni, nj = np.linalg.norm(vectors[i]), np.linalg.norm(vectors[j])
                if ni > 0 and nj > 0:
                    sim_matrix[i, j] = np.dot(vectors[i], vectors[j]) / (ni * nj)

        fig, ax = self.plt.subplots(figsize=(5, 4), facecolor="#12162a")
        im = ax.imshow(sim_matrix, cmap="RdYlBu_r", vmin=0, vmax=1)
        ax.set_title("Similitud entre documentos", color="white", fontsize=10)
        short_labels = [l[:12] for l in labels]
        ax.set_xticks(range(n))
        ax.set_yticks(range(n))
        ax.set_xticklabels(short_labels, rotation=45, ha="right", fontsize=6, color="white")
        ax.set_yticklabels(short_labels, fontsize=6, color="white")
        self.plt.colorbar(im, ax=ax, fraction=0.046)
        fig.patch.set_facecolor("#12162a")
        return self._fig_to_bytes(fig, dpi)

    def _fig_to_bytes(self, fig, dpi: int) -> bytes:
        buf = BytesIO()
        fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor=fig.get_facecolor())
        self.plt.close(fig)
        buf.seek(0)
        return buf.read()


class SOMGridWidget(Widget):
    """
    Widget Kivy nativo para mapa SOM interactivo.

    Cada celda representa una neurona del SOM.
    Al tocar una celda, se muestran los documentos asociados a esa BMU.
    """

    def __init__(self, result=None, documents=None, on_cell_selected=None, **kwargs):
        super().__init__(**kwargs)
        self.result = result
        self.documents = documents or []
        self.on_cell_selected = on_cell_selected
        self.selected_cell = None

        self.bind(pos=self._draw_grid, size=self._draw_grid)

    def set_data(self, result, documents):
        """Actualiza el resultado SOM y los documentos."""
        self.result = result
        self.documents = documents or []
        self.selected_cell = None
        self._draw_grid()

    @staticmethod
    def get_cluster_color(cluster_id: int):
        if cluster_id < 0:
            return (0.3, 0.3, 0.35, 1)
        return CLUSTER_COLORS[cluster_id % len(CLUSTER_COLORS)]

    def _documents_in_cell(self, row: int, col: int):
        """Retorna los documentos cuyo BMU coincide con la celda."""
        return [
            doc for doc in self.documents
            if doc.bmu_position == (row, col)
        ]

    def _draw_grid(self, *args):
        self.canvas.clear()

        if not self.result or self.result.neuron_clusters is None:
            return

        rows, cols = self.result.som_grid

        if rows <= 0 or cols <= 0:
            return

        cell_w = self.width / cols
        cell_h = self.height / rows

        with self.canvas:
            # Fondo general del widget
            Color(*COLOR_BACKGROUND)
            Rectangle(pos=self.pos, size=self.size)

            for row in range(rows):
                for col in range(cols):
                    # Invertimos la fila para que la fila 0 quede arriba visualmente
                    x = self.x + col * cell_w
                    y = self.y + (rows - 1 - row) * cell_h

                    cluster_id = int(self.result.neuron_clusters[row, col])
                    Color(*self.get_cluster_color(cluster_id))
                    Rectangle(pos=(x, y), size=(cell_w, cell_h))

                    # Borde de la celda
                    Color(1, 1, 1, 0.18)
                    Line(rectangle=(x, y, cell_w, cell_h), width=1)

                    # Punto blanco si hay documentos en esa neurona
                    docs_here = self._documents_in_cell(row, col)
                    if docs_here:
                        radius = min(cell_w, cell_h) * min(0.45, 0.18 + 0.04 * len(docs_here))
                        Color(1, 1, 1, 0.9)
                        Ellipse(
                            pos=(
                                x + (cell_w / 2) - (radius / 2),
                                y + (cell_h / 2) - (radius / 2),
                            ),
                            size=(radius, radius),
                        )

                    # Resaltar celda seleccionada
                    if self.selected_cell == (row, col):
                        Color(*COLOR_ACCENT)
                        Line(rectangle=(x + 1, y + 1, cell_w - 2, cell_h - 2), width=2)

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return super().on_touch_down(touch)

        if not self.result or self.result.neuron_clusters is None:
            return True

        rows, cols = self.result.som_grid
        cell_w = self.width / cols
        cell_h = self.height / rows

        col = int((touch.x - self.x) / cell_w)
        visual_row = int((touch.y - self.y) / cell_h)

        # Como dibujamos la fila 0 arriba, invertimos el cálculo
        row = rows - 1 - visual_row

        if not (0 <= row < rows and 0 <= col < cols):
            return True

        self.selected_cell = (row, col)
        self._draw_grid()

        cluster_id = int(self.result.neuron_clusters[row, col])
        docs_here = self._documents_in_cell(row, col)

        if self.on_cell_selected:
            self.on_cell_selected(row, col, cluster_id, docs_here)

        return True
