"""Pantalla de resultados experimentales del SOM."""

import csv
import os

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView

from screens.widgets import HeaderLabel, InfoCard, StyledButton
from utils.constants import COLOR_BACKGROUND, COLOR_TEXT


class ExperimentsScreen(Screen):
    """Muestra los resultados generados por run_experiments.py."""

    def build_ui(self):
        root = BoxLayout(
            orientation="vertical",
            padding=dp(16),
            spacing=dp(10),
        )

        from kivy.graphics import Color, Rectangle
        with root.canvas.before:
            Color(*COLOR_BACKGROUND)
            self._bg = Rectangle()

        root.bind(
            pos=lambda *a: setattr(self._bg, "pos", root.pos),
            size=lambda *a: setattr(self._bg, "size", root.size),
        )

        root.add_widget(HeaderLabel(text="Experimentos SOM", size_hint_y=None))

        info = InfoCard(height=dp(80))
        info.add_widget(Label(
            text=(
                "Esta pantalla muestra la comparacion de configuraciones SOM.\n"
                "Los datos vienen de docs/experiment_results.csv."
            ),
            color=COLOR_TEXT,
            font_size=dp(12),
            text_size=(dp(320), None),
            halign="left",
        ))
        root.add_widget(info)

        scroll = ScrollView(size_hint=(1, 1))

        self.results_card = InfoCard()
        self.results_card.bind(minimum_height=self.results_card.setter("height"))

        self.results_label = Label(
            text="Cargando resultados experimentales...",
            color=COLOR_TEXT,
            font_size=dp(12),
            size_hint_y=None,
            halign="left",
            valign="top",
        )

        self.results_label.bind(
            texture_size=lambda w, s: setattr(w, "height", s[1] + dp(40)),
            size=lambda w, s: setattr(w, "text_size", (s[0] - dp(16), None)),
        )

        self.results_label.bind(
            height=lambda w, h: setattr(self.results_card, "height", h + dp(40))
        )

        self.results_card.add_widget(self.results_label)
        scroll.add_widget(self.results_card)
        root.add_widget(scroll)

        btn_refresh = StyledButton(text="Actualizar Resultados", size_hint_y=None)
        btn_refresh.bind(on_press=lambda *_: self._load_results())
        root.add_widget(btn_refresh)

        btn_back = StyledButton(text="Volver al Inicio", size_hint_y=None)
        btn_back.bind(on_press=lambda _: setattr(self.manager, "current", "home"))
        root.add_widget(btn_back)

        self.add_widget(root)

    def on_enter(self):
        self._load_results()

    def _load_results(self):
        csv_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "docs",
            "experiment_results.csv",
        )

        if not os.path.exists(csv_path):
            self.results_label.text = (
                "No se encontraron resultados experimentales.\n\n"
                "Primero ejecute este comando desde la raiz del proyecto:\n\n"
                "python run_experiments.py\n\n"
                "Despues vuelva a esta pantalla y presione Actualizar Resultados."
            )
            return

        rows = self._read_csv(csv_path)

        if not rows:
            self.results_label.text = (
                "El archivo experiment_results.csv existe, "
                "pero no contiene resultados validos."
            )
            return

        best_silhouette = max(rows, key=lambda r: self._to_float(r.get("silhouette")))
        lowest_qe = min(rows, key=lambda r: self._to_float(r.get("quantization_error")))
        fastest = min(rows, key=lambda r: self._to_float(r.get("training_time")))

        text = ""

        text += "=== RESUMEN EXPERIMENTAL ===\n\n"

        text += "Mejor Silhouette:\n"
        text += (
            f"- {best_silhouette.get('config')}: "
            f"{self._to_float(best_silhouette.get('silhouette')):.4f}\n\n"
        )

        text += "Menor error de cuantizacion:\n"
        text += (
            f"- {lowest_qe.get('config')}: "
            f"{self._to_float(lowest_qe.get('quantization_error')):.4f}\n\n"
        )

        text += "Configuracion mas rapida:\n"
        text += (
            f"- {fastest.get('config')}: "
            f"{self._to_float(fastest.get('training_time')):.2f}s\n\n"
        )

        text += "=== TABLA DE CONFIGURACIONES ===\n\n"

        for row in rows:
            text += (
                f"Config: {row.get('config')}\n"
                f"Grid: {row.get('rows')}x{row.get('cols')}\n"
                f"Learning rate: {row.get('learning_rate')}\n"
                f"Sigma: {row.get('sigma')}\n"
                f"Iteraciones: {row.get('iterations')}\n"
                f"Tiempo: {self._to_float(row.get('training_time')):.2f}s\n"
                f"QE: {self._to_float(row.get('quantization_error')):.4f}\n"
                f"TE: {self._to_float(row.get('topographic_error')):.4f}\n"
                f"Silhouette: {self._to_float(row.get('silhouette')):.4f}\n"
                f"Davies-Bouldin: {self._to_float(row.get('davies_bouldin')):.4f}\n"
                f"Clusters: {row.get('n_clusters')}\n"
                "-----------------------------\n"
            )

        text += "\nInterpretacion:\n"
        text += (
            "- Silhouette alto indica clusters mas separados.\n"
            "- QE bajo indica mejor ajuste de los documentos a sus BMU.\n"
            "- TE bajo indica mejor conservacion de la topologia.\n"
            "- El tiempo permite comparar costo computacional.\n"
        )

        self.results_label.text = text

    def _read_csv(self, filepath):
        try:
            with open(filepath, "r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                return list(reader)
        except Exception as e:
            self.results_label.text = f"Error leyendo experiment_results.csv: {e}"
            return []

    @staticmethod
    def _to_float(value):
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0