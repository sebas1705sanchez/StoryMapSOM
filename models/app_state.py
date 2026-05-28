"""Estado global de la aplicación (patrón Singleton simplificado)."""

from typing import List, Optional

import numpy as np

from models.document import Document
from models.som_result import SOMResult
from preprocessing.text_preprocessor import TextPreprocessor
from som.som_trainer import SOMTrainer


class AppState:
    """Almacena datos compartidos entre pantallas."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.documents: List[Document] = []
        self.vectors: Optional[np.ndarray] = None
        self.processed_texts: List[str] = []
        self.som_result: Optional[SOMResult] = None
        self.preprocessor = TextPreprocessor()
        self.trainer: Optional[SOMTrainer] = None
        self.is_training = False
        self.status_message = ""
        self.som_params = {}
        self._initialized = True

    def reset(self):
        self.documents = []
        self.vectors = None
        self.processed_texts = []
        self.som_result = None
        self.trainer = None
        self.is_training = False
        self.status_message = ""

    def add_documents(self, docs: List[Document]):
        self.documents.extend(docs)

    def process_nlp(self) -> bool:
        if len(self.documents) < 3:
            self.status_message = "Se necesitan al menos 3 documentos"
            return False
        self.vectors, self.processed_texts = self.preprocessor.process_documents(self.documents)
        self.status_message = f"NLP completado: {self.vectors.shape[0]} docs, {self.vectors.shape[1]} features"
        return True

    def get_document_by_index(self, idx: int) -> Optional[Document]:
        if 0 <= idx < len(self.documents):
            return self.documents[idx]
        return None

    def get_cluster_documents(self, cluster_id: int) -> List[Document]:
        return [d for d in self.documents if d.cluster_id == cluster_id]
