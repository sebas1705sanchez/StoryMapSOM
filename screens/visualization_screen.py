"""Pantalla de visualización del mapa SOM."""

from io import BytesIO

from kivy.core.image import Image as CoreImage
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView

from models.app_state import AppState
from screens.widgets import HeaderLabel, StyledButton
from utils.constants import COLOR_BACKGROUND, COLOR_TEXT
from visualization.som_visualizer import SOMVisualizer, SOMGridWidget


class VisualizationScreen(Screen):
    """Muestra mapas SOM, U-Matrix y convergencia."""

    def build_ui(self):
        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        root.canvas.before.clear()
        from kivy.graphics import Color, Rectangle
        with root.canvas.before:
            Color(*COLOR_BACKGROUND)
            self._bg = Rectangle()
        root.bind(pos=lambda *a: setattr(self._bg, "pos", root.pos),
                  size=lambda *a: setattr(self._bg, "size", root.size))

        root.add_widget(HeaderLabel(text="Visualización SOM", size_hint_y=None))

        self.msg_label = Label(
            text="",
            font_size=dp(12),
            color=COLOR_TEXT,
            size_hint_y=None,
            height=dp(78),
            halign="left",
            valign="middle",
        )
        self.msg_label.bind(
            size=lambda w, s: setattr(w, "text_size", (s[0], None))
        )
        root.add_widget(self.msg_label)

        scroll = ScrollView(size_hint=(1, 1))
        self.img_container = BoxLayout(
            orientation="vertical", spacing=dp(8),
            size_hint_y=None, padding=dp(4),
        )
        self.img_container.bind(minimum_height=self.img_container.setter("height"))
        scroll.add_widget(self.img_container)
        root.add_widget(scroll)

        btn_refresh = StyledButton(text="Actualizar Graficos", size_hint_y=None)
        btn_refresh.bind(on_press=self._render_all)
        root.add_widget(btn_refresh)

        btn_back = StyledButton(text="Volver al Inicio", size_hint_y=None)
        btn_back.bind(on_press=lambda _: setattr(self.manager, "current", "home"))
        root.add_widget(btn_back)

        self.add_widget(root)

    def on_enter(self):
        self._render_all()

    def _render_all(self, *_):
        state = AppState()
        self.img_container.clear_widgets()

        if not state.som_result:
            self.msg_label.text = "Entrene el SOM primero en la pantalla de Entrenamiento"
            return

        self.msg_label.text = "Generando visualizaciones..."
        result = state.som_result
        viz = SOMVisualizer()

        # Mapa SOM interactivo nativo en Kivy
        self.img_container.add_widget(
            Label(
                text="Mapa SOM interactivo",
                font_size=dp(13),
                bold=True,
                color=COLOR_TEXT,
                size_hint_y=None,
                height=dp(36),
            )
        )

        interactive_grid = SOMGridWidget(
            result=result,
            documents=state.documents,
            on_cell_selected=self._on_cell_selected,
            size_hint=(1, None),
            height=dp(280),
        )

        self.img_container.add_widget(interactive_grid)

        images_data = [
            ("Mapa de Clusters", viz.render_cluster_map(
                result.som_grid[0], result.som_grid[1],
                result.neuron_clusters, result.bmu_positions,
            )),
            ("Matriz-U", viz.render_u_matrix(result.u_matrix)),
            ("Mapa de Hits", viz.render_hit_map(result.hit_map)),
            ("Convergencia", viz.render_convergence(result.convergence_history)),
        ]

        if state.vectors is not None:
            labels = [d.title for d in state.documents]
            images_data.append(
                ("Similitud", viz.render_similarity_heatmap(state.vectors, labels))
            )

        for title, png_bytes in images_data:
            self.img_container.add_widget(
                Label(text=title, font_size=dp(13), bold=True, color=COLOR_TEXT,
                      size_hint_y=None, height=dp(24))
            )
            img = self._bytes_to_image(png_bytes)
            self.img_container.add_widget(img)

        self.msg_label.text = (
            f"OK: {len(images_data)} visualizaciones generadas.\n"
            "Toque una celda del mapa interactivo para ver sus documentos."
        )

    def _on_cell_selected(self, row, col, cluster_id, docs):
        """Muestra información de la celda seleccionada en el mapa interactivo."""
        state = AppState()

        keywords = []
        if state.som_result:
            keywords = state.som_result.cluster_keywords.get(cluster_id, [])

        topic_text = ", ".join(keywords) if keywords else "Sin palabras clave"

        lines = [
            f"Celda seleccionada: ({row}, {col}) | Cluster: {cluster_id}",
            f"Palabras clave: {topic_text}",
        ]

        if docs:
            titles = [doc.title for doc in docs]
            visible_titles = titles[:4]

            lines.append("Documentos en esta celda:")
            for title in visible_titles:
                lines.append(f"- {title}")

            if len(titles) > 4:
                lines.append(f"... y {len(titles) - 4} mas")
        else:
            lines.append("No hay documentos asignados a esta neurona.")

        self.msg_label.text = "\n".join(lines)

    def _bytes_to_image(self, png_bytes: bytes) -> Image:
        core_img = CoreImage(BytesIO(png_bytes), ext="png")
        widget = Image(texture=core_img.texture, size_hint=(1, None), height=dp(220))
        return widget
