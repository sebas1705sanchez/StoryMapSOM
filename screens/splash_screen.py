"""Pantalla de splash / bienvenida."""

from kivy.clock import Clock
from kivy.uix.screenmanager import Screen

from utils.constants import APP_NAME, COLOR_BACKGROUND, COLOR_PRIMARY, COLOR_TEXT


class SplashScreen(Screen):
    """Splash con transición automática al Home."""

    def on_enter(self):
        Clock.schedule_once(self._go_home, 2.5)

    def _go_home(self, dt):
        if self.manager:
            self.manager.current = "home"

    def build_ui(self):
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.metrics import dp

        layout = BoxLayout(orientation="vertical", padding=dp(32), spacing=dp(16))
        layout.canvas.before.clear()
        from kivy.graphics import Color, Rectangle
        with layout.canvas.before:
            Color(*COLOR_BACKGROUND)
            self._bg = Rectangle()

        def update_bg(*args):
            self._bg.pos = layout.pos
            self._bg.size = layout.size

        layout.bind(pos=update_bg, size=update_bg)

        title = Label(
            text=APP_NAME,
            font_size=dp(32),
            bold=True,
            color=COLOR_PRIMARY,
        )
        subtitle = Label(
            text="Explorador visual de cuentos\nusando Mapas Autoorganizados",
            font_size=dp(16),
            color=COLOR_TEXT,
            halign="center",
        )
        subtitle.bind(size=lambda w, s: setattr(w, "text_size", s))

        version = Label(
            text="Computación Blanda — v1.0",
            font_size=dp(12),
            color=(0.6, 0.6, 0.65, 1),
        )

        layout.add_widget(title)
        layout.add_widget(subtitle)
        layout.add_widget(version)
        self.add_widget(layout)
