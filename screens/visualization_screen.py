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
from visualization.som_visualizer import SOMVisualizer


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
            text="", font_size=dp(12), color=COLOR_TEXT,
            size_hint_y=None, height=dp(24),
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

        btn_refresh = StyledButton(text="🔄  Actualizar Gráficos", size_hint_y=None)
        btn_refresh.bind(on_press=self._render_all)
        root.add_widget(btn_refresh)

        btn_back = StyledButton(text="← Volver al Inicio", size_hint_y=None)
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

        self.msg_label.text = f"✓ {len(images_data)} visualizaciones generadas"

    def _bytes_to_image(self, png_bytes: bytes) -> Image:
        core_img = CoreImage(BytesIO(png_bytes), ext="png")
        widget = Image(texture=core_img.texture, size_hint=(1, None), height=dp(220))
        return widget
