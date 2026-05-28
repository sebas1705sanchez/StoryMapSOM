"""Pantalla de configuración de parámetros SOM."""

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.textinput import TextInput

from models.app_state import AppState
from screens.widgets import HeaderLabel, InfoCard, StyledButton
from utils.constants import (
    COLOR_BACKGROUND,
    COLOR_TEXT,
    DEFAULT_ITERATIONS,
    DEFAULT_LEARNING_RATE,
    DEFAULT_SOM_COLS,
    DEFAULT_SOM_ROWS,
    DEFAULT_SIGMA,
)


class SettingsScreen(Screen):
    """Configura parámetros del SOM antes del entrenamiento."""

    def build_ui(self):
        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        root.canvas.before.clear()
        from kivy.graphics import Color, Rectangle
        with root.canvas.before:
            Color(*COLOR_BACKGROUND)
            self._bg = Rectangle()
        root.bind(pos=lambda *a: setattr(self._bg, "pos", root.pos),
                  size=lambda *a: setattr(self._bg, "size", root.size))

        root.add_widget(HeaderLabel(text="Configuración SOM", size_hint_y=None))

        info = InfoCard(height=dp(60))
        info.add_widget(Label(
            text="Ajuste los hiperparámetros del mapa autoorganizado.\n"
                 "Valores menores = más rápido en móvil.",
            color=COLOR_TEXT, font_size=dp(12),
            text_size=(dp(320), None), halign="left",
        ))
        root.add_widget(info)

        self.inputs = {}
        params = [
            ("rows", "Filas del SOM", str(DEFAULT_SOM_ROWS)),
            ("cols", "Columnas del SOM", str(DEFAULT_SOM_COLS)),
            ("learning_rate", "Learning Rate (α)", str(DEFAULT_LEARNING_RATE)),
            ("sigma", "Sigma (σ)", str(DEFAULT_SIGMA)),
            ("iterations", "Iteraciones", str(DEFAULT_ITERATIONS)),
        ]

        for key, label, default in params:
            row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
            row.add_widget(Label(
                text=label, color=COLOR_TEXT, font_size=dp(13),
                size_hint_x=0.55, halign="left",
            ))
            inp = TextInput(
                text=default, multiline=False,
                size_hint_x=0.45, background_color=(0.15, 0.17, 0.25, 1),
                foreground_color=COLOR_TEXT, padding=[dp(8), dp(12)],
            )
            self.inputs[key] = inp
            row.add_widget(inp)
            root.add_widget(row)

        btn_save = StyledButton(text="Guardar Configuracion", size_hint_y=None)
        btn_save.bind(on_press=self._save)
        root.add_widget(btn_save)

        self.status = Label(
            text="", font_size=dp(12), color=(0.5, 0.9, 0.5, 1),
            size_hint_y=None, height=dp(24),
        )
        root.add_widget(self.status)

        btn_back = StyledButton(text="Volver al Inicio", size_hint_y=None)
        btn_back.bind(on_press=lambda _: setattr(self.manager, "current", "home"))
        root.add_widget(btn_back)

        self.add_widget(root)
        self._load_current()

    def _load_current(self):
        state = AppState()
        params = getattr(state, "som_params", {})
        for key, inp in self.inputs.items():
            if key in params:
                inp.text = str(params[key])

    def _save(self, *_):
        try:
            params = {
                "rows": max(3, min(20, int(self.inputs["rows"].text))),
                "cols": max(3, min(20, int(self.inputs["cols"].text))),
                "learning_rate": max(0.01, min(1.0, float(self.inputs["learning_rate"].text))),
                "sigma": max(0.1, min(5.0, float(self.inputs["sigma"].text))),
                "iterations": max(100, min(2000, int(self.inputs["iterations"].text))),
            }
            state = AppState()
            state.som_params = params
            self.status.text = (
                f"OK: Configurado: {params['rows']}x{params['cols']}, "
                f"α={params['learning_rate']}, iter={params['iterations']}"
            )
        except ValueError:
            self.status.text = "ERROR: Valores invalidos. Revise los campos."
