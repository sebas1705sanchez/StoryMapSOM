"""Widgets reutilizables para la UI móvil."""

from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label

from utils.constants import COLOR_PRIMARY, COLOR_SURFACE, COLOR_TEXT


class StyledButton(Button):
    """Botón con estilo moderno para móvil."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = COLOR_PRIMARY
        self.color = COLOR_TEXT
        self.font_size = dp(14)
        self.bold = True
        self.size_hint_y = None
        self.height = dp(48)
        self.padding = [dp(16), dp(8)]


class CardLabel(Label):
    """Etiqueta dentro de una tarjeta visual."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.color = COLOR_TEXT
        self.font_size = dp(13)
        self.halign = "left"
        self.valign = "middle"
        self.bind(size=self._update_text_size)

    def _update_text_size(self, *args):
        self.text_size = (self.width - dp(16), None)


class HeaderLabel(Label):
    """Título de sección."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.color = COLOR_TEXT
        self.font_size = dp(20)
        self.bold = True
        self.size_hint_y = None
        self.height = dp(40)
        self.halign = "left"
        self.valign = "middle"
        self.bind(size=self._update_text_size)

    def _update_text_size(self, *args):
        self.text_size = (self.width, None)


class InfoCard(BoxLayout):
    """Tarjeta informativa con fondo redondeado."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = dp(12)
        self.spacing = dp(6)
        self.size_hint_y = None
        with self.canvas.before:
            Color(*COLOR_SURFACE)
            self._bg = RoundedRectangle(radius=[dp(12)])
        self.bind(pos=self._update_bg, size=self._update_bg)

    def _update_bg(self, *args):
        self._bg.pos = self.pos
        self._bg.size = self.size
