"""Pantalla de entrenamiento SOM con progreso en hilo separado."""

import threading

from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.progressbar import ProgressBar
from kivy.uix.screenmanager import Screen

from models.app_state import AppState
from screens.widgets import HeaderLabel, InfoCard, StyledButton
from som.som_trainer import SOMTrainer
from utils.constants import (
    COLOR_BACKGROUND,
    COLOR_TEXT,
    DEFAULT_ITERATIONS,
    DEFAULT_LEARNING_RATE,
    DEFAULT_SOM_COLS,
    DEFAULT_SOM_ROWS,
    DEFAULT_SIGMA,
)


class TrainingScreen(Screen):
    """Entrena SOM en background thread para no bloquear UI."""

    def build_ui(self):
        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        root.canvas.before.clear()
        from kivy.graphics import Color, Rectangle
        with root.canvas.before:
            Color(*COLOR_BACKGROUND)
            self._bg = Rectangle()
        root.bind(pos=lambda *a: setattr(self._bg, "pos", root.pos),
                  size=lambda *a: setattr(self._bg, "size", root.size))

        root.add_widget(HeaderLabel(text="Entrenamiento SOM", size_hint_y=None))

        self.info_card = InfoCard(height=dp(120))
        self.info_label = Label(
            text="Presione 'Iniciar' para entrenar el mapa autoorganizado.",
            color=COLOR_TEXT, font_size=dp(13),
            text_size=(dp(300), None), halign="left",
        )
        self.info_label.bind(size=lambda w, s: setattr(w, "text_size", (s[0], None)))
        self.info_card.add_widget(self.info_label)
        root.add_widget(self.info_card)

        self.progress = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(20))
        root.add_widget(self.progress)

        self.status_label = Label(
            text="", font_size=dp(12), color=(0.5, 0.9, 0.5, 1),
            size_hint_y=None, height=dp(24),
        )
        root.add_widget(self.status_label)

        btn_train = StyledButton(text="▶  Iniciar Entrenamiento")
        btn_train.bind(on_press=self._start_training)
        self.btn_train = btn_train
        root.add_widget(btn_train)

        btn_back = StyledButton(text="← Volver al Inicio", size_hint_y=None)
        btn_back.bind(on_press=lambda _: setattr(self.manager, "current", "home"))
        root.add_widget(btn_back)

        self.add_widget(root)

    def _start_training(self, *_):
        state = AppState()
        if state.is_training:
            return

        if len(state.documents) < 3:
            self.status_label.text = "✗ Cargue al menos 3 documentos primero"
            return

        if state.vectors is None:
            if not state.process_nlp():
                self.status_label.text = "✗ Error en preprocesamiento NLP"
                return

        if state.vectors is None:
            self.status_label.text = "✗ Error en preprocesamiento NLP"
            return

        state.is_training = True
        self.btn_train.disabled = True
        self.status_label.text = "Entrenando SOM..."
        self.progress.value = 0

        params = getattr(state, "som_params", {})
        trainer = SOMTrainer(
            rows=params.get("rows", DEFAULT_SOM_ROWS),
            cols=params.get("cols", DEFAULT_SOM_COLS),
            learning_rate=params.get("learning_rate", DEFAULT_LEARNING_RATE),
            sigma=params.get("sigma", DEFAULT_SIGMA),
            iterations=params.get("iterations", DEFAULT_ITERATIONS),
        )

        def progress_cb(current, total, q_error):
            Clock.schedule_once(
                lambda dt: self._update_progress(current, total, q_error), 0
            )

        def train_thread():
            try:
                feature_names = state.preprocessor.get_feature_names()
                result = trainer.train(
                    state.vectors,
                    feature_names=feature_names,
                    progress_callback=progress_cb,
                )
                trainer.assign_documents(state.documents, result)
                state.som_result = result
                state.trainer = trainer
                Clock.schedule_once(lambda dt: self._on_complete(result), 0)
            except Exception as e:
                Clock.schedule_once(lambda dt: self._on_error(str(e)), 0)

        threading.Thread(target=train_thread, daemon=True).start()

    def _update_progress(self, current, total, q_error):
        self.progress.value = (current / total) * 100
        self.info_label.text = (
            f"Iteración: {current}/{total}\n"
            f"Error cuantización: {q_error:.4f}\n"
            f"Entrenando neuronas {getattr(AppState(), 'som_params', {}).get('rows', DEFAULT_SOM_ROWS)}x"
            f"{getattr(AppState(), 'som_params', {}).get('cols', DEFAULT_SOM_COLS)}..."
        )

    def _on_complete(self, result):
        state = AppState()
        state.is_training = False
        state.status_message = (
            f"SOM entrenado correctamente: {result.n_clusters} clusters, "
            f"QE={result.quantization_error:.4f}"
        )

        self.btn_train.disabled = False
        self.progress.value = 100
        self.status_label.text = "✓ Entrenamiento completado"
        self.info_label.text = (
            f"Tiempo: {result.training_time:.2f}s\n"
            f"Error cuantización: {result.quantization_error:.4f}\n"
            f"Error topográfico: {result.topographic_error:.4f}\n"
            f"Clusters detectados: {result.n_clusters}"
        )

    def _on_error(self, error_msg):
        state = AppState()
        state.is_training = False
        self.btn_train.disabled = False
        self.status_label.text = f"✗ Error: {error_msg}"
