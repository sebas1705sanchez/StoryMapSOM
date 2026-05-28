"""Pantalla de métricas y resultados del SOM."""

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView

from models.app_state import AppState
from screens.widgets import HeaderLabel, InfoCard, StyledButton
from utils.constants import COLOR_BACKGROUND, COLOR_TEXT


class MetricsScreen(Screen):
    """Muestra métricas de clustering, errores SOM y resumen."""

    def build_ui(self):
        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        root.canvas.before.clear()
        from kivy.graphics import Color, Rectangle
        with root.canvas.before:
            Color(*COLOR_BACKGROUND)
            self._bg = Rectangle()
        root.bind(pos=lambda *a: setattr(self._bg, "pos", root.pos),
                  size=lambda *a: setattr(self._bg, "size", root.size))

        root.add_widget(HeaderLabel(text="Métricas y Resultados", size_hint_y=None))

        scroll = ScrollView(size_hint=(1, 1))
        self.metrics_card = InfoCard()
        self.metrics_label = Label(
            text="Entrene el SOM para ver métricas.",
            color=COLOR_TEXT, font_size=dp(13),
            size_hint_y=None,
        )
        self.metrics_label.bind(
            texture_size=lambda w, s: setattr(w, "height", s[1] + dp(40)),
            size=lambda w, s: setattr(w, "text_size", (s[0] - dp(16), None)),
        )
        self.metrics_card.add_widget(self.metrics_label)
        scroll.add_widget(self.metrics_card)
        root.add_widget(scroll)

        btn_back = StyledButton(text="← Volver al Inicio", size_hint_y=None)
        btn_back.bind(on_press=lambda _: setattr(self.manager, "current", "home"))
        root.add_widget(btn_back)

        self.add_widget(root)

    def on_enter(self):
        self._update_metrics()

    def _update_metrics(self):
        state = AppState()
        if not state.som_result:
            self.metrics_label.text = "Entrene el SOM para ver métricas."
            return

        r = state.som_result
        m = r.metrics

        cluster_summary = "═══ TEMAS DETECTADOS POR CLUSTER ═══\n"

        for cluster_id, keywords in sorted(r.cluster_keywords.items()):
            docs_in_cluster = state.get_cluster_documents(cluster_id)
            words = ", ".join(keywords) if keywords else "Sin palabras clave"

            cluster_summary += (
                f"Cluster {cluster_id}: {words}\n"
                f"  Documentos: {len(docs_in_cluster)}\n"
            )

        cluster_summary += "\n"

        text = (
            "═══ PARÁMETROS SOM ═══\n"
            f"Grid: {r.som_grid[0]} × {r.som_grid[1]}\n"
            f"Learning rate: {r.learning_rate}\n"
            f"Sigma: {r.sigma}\n"
            f"Iteraciones: {r.iterations}\n"
            f"Tiempo entrenamiento: {r.training_time:.2f} s\n\n"
            "═══ ERRORES SOM ═══\n"
            f"Error cuantización (QE): {r.quantization_error:.4f}\n"
            f"  → Distancia promedio doc→BMU (menor = mejor)\n"
            f"Error topográfico (TE): {r.topographic_error:.4f}\n"
            f"  → Preservación de topología (menor = mejor)\n\n"
            "═══ MÉTRICAS CLUSTERING ═══\n"
            f"Silhouette Score: {m.get('silhouette', 0):.4f}\n"
            f"  → [-1, 1] mayor es mejor\n"
            f"Davies-Bouldin Index: {m.get('davies_bouldin', 0):.4f}\n"
            f"  → Menor es mejor\n"
            f"Calinski-Harabasz: {m.get('calinski_harabasz', 0):.2f}\n"
            f"  → Mayor es mejor\n"
            f"N° Clusters: {r.n_clusters}\n\n"
            + cluster_summary +
            "═══ DOCUMENTOS ═══\n"
        )

        for doc in state.documents:
            text += f"  [{doc.cluster_id}] {doc.title} → BMU{doc.bmu_position}\n"

        self.metrics_label.text = text
