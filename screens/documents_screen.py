"""Pantalla de carga y gestión de documentos."""

import os

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.recycleview import RecycleView
from kivy.uix.recycleview.views import RecycleDataViewBehavior
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView

from models.app_state import AppState
from screens.widgets import HeaderLabel, InfoCard, StyledButton
from utils.constants import COLOR_BACKGROUND, COLOR_TEXT
from utils.file_loader import load_csv_file, load_txt_directory


class DocumentItem(RecycleDataViewBehavior, BoxLayout):
    """Item de lista de documentos."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.size_hint_y = None
        self.height = dp(70)
        self.padding = [dp(8), dp(4)]
        self.spacing = dp(2)

        self.title_label = Label(
            font_size=dp(14), bold=True, color=COLOR_TEXT,
            size_hint_y=None, height=dp(22), halign="left",
        )
        self.preview_label = Label(
            font_size=dp(11), color=(0.65, 0.65, 0.7, 1),
            size_hint_y=None, height=dp(36), halign="left",
        )
        self.title_label.bind(size=lambda w, s: setattr(w, "text_size", (s[0], None)))
        self.preview_label.bind(size=lambda w, s: setattr(w, "text_size", (s[0], None)))
        self.add_widget(self.title_label)
        self.add_widget(self.preview_label)

    def refresh_view_attrs(self, rv, index, data):
        self.index = index
        self.title_label.text = data.get("title", "")
        self.preview_label.text = data.get("preview", "")
        return super().refresh_view_attrs(rv, index, data)


class DocumentList(RecycleView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        from kivy.uix.recycleboxlayout import RecycleBoxLayout
        self.viewclass = "DocumentItem"
        self.data = []
        layout = RecycleBoxLayout(default_size=(None, dp(70)), default_size_hint=(1, None), size_hint_y=None)
        layout.bind(minimum_height=layout.setter("height"))
        self.add_widget(layout)


class DocumentsScreen(Screen):
    """Carga TXT/CSV y muestra lista de documentos."""

    def build_ui(self):
        from kivy.factory import Factory
        Factory.register("DocumentItem", cls=DocumentItem)

        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        root.canvas.before.clear()
        from kivy.graphics import Color, Rectangle
        with root.canvas.before:
            Color(*COLOR_BACKGROUND)
            self._bg = Rectangle()
        root.bind(pos=lambda *a: setattr(self._bg, "pos", root.pos),
                  size=lambda *a: setattr(self._bg, "size", root.size))

        root.add_widget(HeaderLabel(text="Gestión de Documentos", size_hint_y=None))

        self.msg_label = Label(
            text="", font_size=dp(12), color=(0.5, 0.9, 0.5, 1),
            size_hint_y=None, height=dp(24),
        )
        root.add_widget(self.msg_label)

        btn_row = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(48))
        btn_sample = StyledButton(text="Cargar Dataset Demo")
        btn_sample.bind(on_press=self._load_sample)
        btn_clear = StyledButton(text="Limpiar")
        btn_clear.background_color = (0.5, 0.2, 0.2, 1)
        btn_clear.bind(on_press=self._clear)
        btn_row.add_widget(btn_sample)
        btn_row.add_widget(btn_clear)
        root.add_widget(btn_row)

        self.doc_list = DocumentList(size_hint=(1, 1))
        root.add_widget(self.doc_list)

        btn_back = StyledButton(text="Volver al Inicio", size_hint_y=None)
        btn_back.bind(on_press=lambda _: setattr(self.manager, "current", "home"))
        root.add_widget(btn_back)

        self.add_widget(root)

    def on_enter(self):
        self._refresh_list()

    def _load_sample(self, *_):
        state = AppState()

        # Limpia todo el estado anterior antes de cargar nuevos documentos
        state.reset()

        dataset_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "datasets")
        csv_path = os.path.join(dataset_dir, "cuentos_demo.csv")

        if os.path.exists(csv_path):
            docs = load_csv_file(csv_path)
            state.documents = docs

            # Asegura que no queden resultados anteriores
            state.vectors = None
            state.processed_texts = []
            state.som_result = None
            state.trainer = None
            state.is_training = False

            self.msg_label.text = f"OK: {len(docs)} cuentos demo cargados"
        else:
            txt_docs = load_txt_directory(dataset_dir)

            if txt_docs:
                state.documents = txt_docs

                # Asegura que no queden resultados anteriores
                state.vectors = None
                state.processed_texts = []
                state.som_result = None
                state.trainer = None
                state.is_training = False

                self.msg_label.text = f"✓ {len(txt_docs)} archivos TXT cargados"
            else:
                self.msg_label.text = "ERROR: No se encontro dataset demo"

        self._refresh_list()

    def _clear(self, *_):
        AppState().reset()
        self.msg_label.text = "Documentos eliminados"
        self._refresh_list()

    def _refresh_list(self):
        state = AppState()
        self.doc_list.data = [
            {"title": d.title, "preview": d.preview}
            for d in state.documents
        ]
