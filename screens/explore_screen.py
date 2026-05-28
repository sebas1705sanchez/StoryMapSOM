"""Pantalla de exploración de documentos y similitud."""

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner

from models.app_state import AppState
from screens.widgets import HeaderLabel, InfoCard, StyledButton
from utils.constants import COLOR_BACKGROUND, COLOR_TEXT, CLUSTER_COLORS


class ExploreScreen(Screen):
    """Explora documentos, clusters y documentos similares."""

    def build_ui(self):
        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        root.canvas.before.clear()
        from kivy.graphics import Color, Rectangle
        with root.canvas.before:
            Color(*COLOR_BACKGROUND)
            self._bg = Rectangle()
        root.bind(pos=lambda *a: setattr(self._bg, "pos", root.pos),
                  size=lambda *a: setattr(self._bg, "size", root.size))

        root.add_widget(HeaderLabel(text="Explorar Documentos", size_hint_y=None))

        self.spinner = Spinner(
            text="Seleccionar documento",
            values=[],
            size_hint_y=None,
            height=dp(44),
            background_color=(0.2, 0.25, 0.35, 1),
            color=COLOR_TEXT,
        )
        self.spinner.bind(text=self._on_document_selected)
        root.add_widget(self.spinner)

        scroll = ScrollView(size_hint=(1, 1))
        self.detail_card = InfoCard()
        self.detail_label = Label(
            text="Seleccione un documento para explorar.",
            color=COLOR_TEXT, font_size=dp(13),
            size_hint_y=None,
        )
        self.detail_label.bind(
            texture_size=lambda w, s: setattr(w, "height", s[1] + dp(20)),
            size=lambda w, s: setattr(w, "text_size", (s[0] - dp(16), None)),
        )
        self.detail_card.add_widget(self.detail_label)
        scroll.add_widget(self.detail_card)
        root.add_widget(scroll)

        btn_back = StyledButton(text="← Volver al Inicio", size_hint_y=None)
        btn_back.bind(on_press=lambda _: setattr(self.manager, "current", "home"))
        root.add_widget(btn_back)

        self.add_widget(root)

    def on_enter(self):
        state = AppState()
        if state.documents:
            self.spinner.values = [d.title for d in state.documents]
            if self.spinner.values:
                self.spinner.text = self.spinner.values[0]
        else:
            self.spinner.values = ["Sin documentos"]
            self.detail_label.text = "Cargue documentos y entrene el SOM primero."

    def _on_document_selected(self, spinner, text):
        state = AppState()

        if not state.documents or text == "Sin documentos":
            return

        idx = next((i for i, d in enumerate(state.documents) if d.title == text), 0)
        doc = state.documents[idx]

        # Si aún no se ha entrenado el SOM, mostrar solo información básica
        if not state.som_result:
            self.detail_label.text = "\n".join([
                f"Documento: {doc.title}",
                f"Palabras: {doc.word_count}",
                "",
                "Este documento ya está cargado, pero todavía no tiene cluster ni BMU.",
                "Primero vaya a 'Entrenar SOM' para generar el mapa autoorganizado.",
                "",
                "-- Vista previa --",
                doc.content[:500] + ("..." if len(doc.content) > 500 else ""),
            ])
            self.detail_label.color = COLOR_TEXT
            return

        cluster_keywords = []
        if state.som_result:
            cluster_keywords = state.som_result.cluster_keywords.get(doc.cluster_id, [])

        topic_text = ", ".join(cluster_keywords) if cluster_keywords else "Sin palabras clave disponibles"

        lines = [
            f"Documento: {doc.title}",
            f"Palabras: {doc.word_count}",
            f"Cluster: {doc.cluster_id}",
            f"BMU: {doc.bmu_position}",
            f"Tema sugerido: {topic_text}",
            "",
            "-- Contenido --",
            doc.content[:500] + ("..." if len(doc.content) > 500 else ""),
        ]

        if state.trainer and state.vectors is not None:
            similar = state.trainer.find_similar_documents(idx, state.vectors, top_k=3)
            lines.append("")
            lines.append("-- Documentos similares --")

            if similar:
                for sim_idx, score in similar:
                    sim_doc = state.documents[sim_idx]
                    lines.append(f"- {sim_doc.title} (similitud: {score:.3f})")
            else:
                lines.append("No se encontraron documentos similares.")

        cluster_docs = state.get_cluster_documents(doc.cluster_id)

        lines.append("")
        lines.append(f"-- Grupo tematico: Cluster {doc.cluster_id} --")

        if cluster_keywords:
            lines.append("Palabras clave: " + ", ".join(cluster_keywords))
            lines.append("")

        has_cluster_docs = False
        for cd in cluster_docs:
            if cd.id != doc.id:
                lines.append(f"- {cd.title}")
                has_cluster_docs = True

        if not has_cluster_docs:
            lines.append("Este documento quedo solo en su grupo.")

        self.detail_label.text = "\n".join(lines)
        self.detail_label.color = COLOR_TEXT
        state = AppState()

        if not state.documents or text == "Sin documentos":
            return

        idx = next((i for i, d in enumerate(state.documents) if d.title == text), 0)
        doc = state.documents[idx]

        # Si aún no se ha entrenado el SOM, mostrar solo información básica
        if not state.som_result:
            self.detail_label.text = "\n".join([
                f"📖 {doc.title}",
                f"Palabras: {doc.word_count}",
                "",
                "Este documento ya está cargado, pero todavía no tiene cluster ni BMU.",
                "Primero vaya a 'Entrenar SOM' para generar el mapa autoorganizado.",
                "",
                "── Vista previa ──",
                doc.content[:500] + ("..." if len(doc.content) > 500 else ""),
            ])
            self.detail_label.color = COLOR_TEXT
            return

        cluster_keywords = []
        if state.som_result:
            cluster_keywords = state.som_result.cluster_keywords.get(doc.cluster_id, [])

        topic_text = ", ".join(cluster_keywords) if cluster_keywords else "Sin palabras clave disponibles"

        lines = [
            f"📖 {doc.title}",
            f"Palabras: {doc.word_count}",
            f"Cluster: {doc.cluster_id}",
            f"BMU: {doc.bmu_position}",
            f"Tema sugerido: {topic_text}",
            "",
            "── Contenido ──",
            doc.content[:500] + ("..." if len(doc.content) > 500 else ""),
        ]

        if state.trainer and state.vectors is not None:
            similar = state.trainer.find_similar_documents(idx, state.vectors, top_k=3)
            lines.append("")
            lines.append("── Documentos similares ──")

            if similar:
                for sim_idx, score in similar:
                    sim_doc = state.documents[sim_idx]
                    lines.append(f"  • {sim_doc.title} (similitud: {score:.3f})")
            else:
                lines.append("  No se encontraron documentos similares.")

        cluster_docs = state.get_cluster_documents(doc.cluster_id)

        lines.append("")
        lines.append(f"── Grupo temático (Cluster {doc.cluster_id}) ──")
        if cluster_keywords:
            lines.append("Palabras clave: " + ", ".join(cluster_keywords))
            lines.append("")

        has_cluster_docs = False
        for cd in cluster_docs:
            if cd.id != doc.id:
                lines.append(f"  • {cd.title}")
                has_cluster_docs = True

        if not has_cluster_docs:
            lines.append("  Este documento quedó solo en su grupo.")

        self.detail_label.text = "\n".join(lines)
        self.detail_label.color = COLOR_TEXT
