"""Pantalla principal con navegación."""

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView

from models.app_state import AppState
from screens.widgets import HeaderLabel, StyledButton
from utils.constants import APP_NAME, COLOR_BACKGROUND, COLOR_TEXT


class HomeScreen(Screen):
    """Menú principal de la aplicación."""

    def build_ui(self):
        state = AppState()
        root = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(12))
        root.canvas.before.clear()
        from kivy.graphics import Color, Rectangle
        with root.canvas.before:
            Color(*COLOR_BACKGROUND)
            self._bg = Rectangle()
        root.bind(pos=lambda *a: setattr(self._bg, "pos", root.pos),
                  size=lambda *a: setattr(self._bg, "size", root.size))

        header = HeaderLabel(text=APP_NAME)
        subtitle = Label(
            text="Análisis NLP + SOM para explorar cuentos",
            font_size=dp(14),
            color=(0.7, 0.7, 0.75, 1),
            size_hint_y=None,
            height=dp(30),
        )

        status = Label(
            text=f"Documentos cargados: {len(state.documents)}",
            font_size=dp(13),
            color=COLOR_TEXT,
            size_hint_y=None,
            height=dp(24),
        )
        self.status_label = status

        scroll = ScrollView(size_hint=(1, 1))
        menu = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
        menu.bind(minimum_height=menu.setter("height"))

        buttons = [
            ("Cargar Documentos", "documents"),
            ("Entrenar SOM", "training"),
            ("Ver Mapa SOM", "visualization"),
            ("Explorar Documentos", "explore"),
            ("Metricas y Resultados", "metrics"),
            ("Experimentos", "experiments"),
            ("Configuracion SOM", "settings"),
        ]

        for text, screen_name in buttons:
            btn = StyledButton(text=text)
            btn.bind(on_press=lambda _, s=screen_name: self._navigate(s))
            menu.add_widget(btn)

        scroll.add_widget(menu)

        root.add_widget(header)
        root.add_widget(subtitle)
        root.add_widget(status)
        root.add_widget(scroll)
        self.add_widget(root)

    def on_enter(self):
        state = AppState()
        if hasattr(self, "status_label"):
            trained = "✓ SOM entrenado" if state.som_result else "SOM no entrenado"
            self.status_label.text = f"Documentos: {len(state.documents)} | {trained}"

    def _navigate(self, screen_name):
        if self.manager:
            self.manager.current = screen_name
