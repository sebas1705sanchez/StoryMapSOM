"""
StoryMap SOM — Explorador visual de cuentos usando Mapas Autoorganizados.

Aplicación móvil Android con Python + Kivy + Buildozer.
Computación Blanda — Proyecto Universitario.
"""

from kivy.config import Config

Config.set("graphics", "width", "360")
Config.set("graphics", "height", "640")
Config.set("kivy", "window_icon", "")

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, SlideTransition

from screens.documents_screen import DocumentsScreen
from screens.explore_screen import ExploreScreen
from screens.home_screen import HomeScreen
from screens.metrics_screen import MetricsScreen
from screens.settings_screen import SettingsScreen
from screens.splash_screen import SplashScreen
from screens.training_screen import TrainingScreen
from screens.visualization_screen import VisualizationScreen
from screens.experiments_screen import ExperimentsScreen
from utils.constants import APP_NAME, COLOR_BACKGROUND


class StoryMapApp(App):
    """Aplicación principal StoryMap SOM."""

    def build(self):
        Window.clearcolor = COLOR_BACKGROUND

        sm = ScreenManager(transition=SlideTransition(duration=0.3))

        screens = [
            ("splash", SplashScreen),
            ("home", HomeScreen),
            ("documents", DocumentsScreen),
            ("training", TrainingScreen),
            ("visualization", VisualizationScreen),
            ("explore", ExploreScreen),
            ("metrics", MetricsScreen),
            ("experiments", ExperimentsScreen),
            ("settings", SettingsScreen),
        ]

        for name, screen_cls in screens:
            screen = screen_cls(name=name)
            screen.build_ui()
            sm.add_widget(screen)

        sm.current = "splash"
        return sm

    def on_pause(self):
        return True


if __name__ == "__main__":
    StoryMapApp().run()
