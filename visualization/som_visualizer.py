"""Visualizaciones compatibles con Kivy para Android."""

from io import BytesIO
from typing import List, Optional, Tuple

import numpy as np

from utils.constants import CLUSTER_COLORS, COLOR_BACKGROUND, COLOR_TEXT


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


class SOMGridWidget:
    """
    Widget Kivy nativo para mapa SOM interactivo (sin matplotlib).
    Más ligero para Android; se usa en pantalla de exploración.
    """

    @staticmethod
    def get_cluster_color(cluster_id: int) -> Tuple[float, float, float, float]:
        if cluster_id < 0:
            return (0.3, 0.3, 0.35, 1)
        return CLUSTER_COLORS[cluster_id % len(CLUSTER_COLORS)]
