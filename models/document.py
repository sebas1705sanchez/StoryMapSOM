"""Modelo de documento textual."""

from dataclasses import dataclass, field
from typing import Optional, Tuple


@dataclass
class Document:
    """Representa un cuento o texto a analizar."""

    id: str
    title: str
    content: str
    source: str = ""
    processed_text: str = ""
    bmu_position: Optional[Tuple[int, int]] = None
    cluster_id: int = -1
    metadata: dict = field(default_factory=dict)

    @property
    def word_count(self) -> int:
        return len(self.content.split())

    @property
    def preview(self) -> str:
        """Primeros 120 caracteres para vista previa."""
        text = self.content.strip()
        if len(text) <= 120:
            return text
        return text[:117] + "..."
