"""Pipeline de preprocesamiento NLP para textos en español."""

import re
import string
from typing import List, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from models.document import Document
from utils.constants import MAX_FEATURES_TFIDF


class TextPreprocessor:
    """
    Pipeline NLP: limpieza → tokenización → stopwords → stemming → TF-IDF.

    Usa NLTK con recursos en español. En Android, los datos se empaquetan
    en el APK o se descargan en el primer uso.
    """

    def __init__(self, language: str = "spanish", max_features: int = MAX_FEATURES_TFIDF):
        self.language = language
        self.max_features = max_features
        self._stopwords = set()
        self._stemmer = None
        self._vectorizer = None
        self._ensure_nltk_resources()

    def _ensure_nltk_resources(self):
        """Descarga recursos NLTK si no están disponibles."""
        try:
            import nltk
            for resource in ("stopwords", "punkt", "punkt_tab"):
                try:
                    nltk.data.find(f"corpora/{resource}" if resource == "stopwords" else f"tokenizers/{resource}")
                except LookupError:
                    nltk.download(resource, quiet=True)
        except Exception:
            pass

        try:
            from nltk.corpus import stopwords
            from nltk.stem import SnowballStemmer

            self._stopwords = set(stopwords.words(self.language))
            self._stemmer = SnowballStemmer(self.language)
        except Exception:
            self._stopwords = self._default_stopwords()
            self._stemmer = None

    @staticmethod
    def _default_stopwords() -> set:
        """Stopwords básicas en español como fallback sin NLTK."""
        return {
            "de", "la", "que", "el", "en", "y", "a", "los", "del", "se", "las",
            "por", "un", "para", "con", "no", "una", "su", "al", "lo", "como",
            "más", "pero", "sus", "le", "ya", "o", "fue", "este", "ha", "sí",
            "porque", "esta", "son", "entre", "cuando", "muy", "sin", "sobre",
            "también", "me", "hasta", "hay", "donde", "quien", "desde", "todo",
            "nos", "durante", "todos", "uno", "les", "ni", "contra", "otros",
            "ese", "eso", "ante", "ellos", "e", "esto", "mí", "antes", "algunos",
            "qué", "unos", "yo", "otro", "otras", "otra", "él", "tanto", "esa",
            "estos", "mucho", "quienes", "nada", "muchos", "cual", "poco", "ella",
            "estar", "estas", "algunas", "algo", "nosotros", "mi", "mis", "tú",
            "te", "ti", "tu", "tus", "ellas", "nosotras", "vosotros", "vosotras",
            "os", "mío", "mía", "míos", "mías", "tuyo", "tuya", "tuyos", "tuyas",
            "suyo", "suya", "suyos", "suyas", "nuestro", "nuestra", "nuestros",
            "nuestras", "vuestro", "vuestra", "vuestros", "vuestras", "esos",
            "esas", "estoy", "estás", "está", "estamos", "estáis", "están",
            "esté", "estés", "estemos", "estéis", "estén", "estaré", "estarás",
            "ser", "es", "soy", "eres", "somos", "sois", "fui", "fuiste", "fueron",
        }

    def clean_text(self, text: str) -> str:
        """Limpieza: minúsculas, eliminar URLs, números y puntuación."""
        text = text.lower()
        text = re.sub(r"http\S+|www\S+", "", text)
        text = re.sub(r"\d+", "", text)
        text = re.sub(r"[^\w\s]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def tokenize(self, text: str) -> List[str]:
        """Tokenización por espacios (robusta en Android)."""
        return text.split()

    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        return [t for t in tokens if t not in self._stopwords and len(t) > 2]

    def stem_tokens(self, tokens: List[str]) -> List[str]:
        if self._stemmer is None:
            return tokens
        return [self._stemmer.stem(t) for t in tokens]

    def preprocess_document(self, doc: Document) -> str:
        """Aplica pipeline completo a un documento."""
        cleaned = self.clean_text(doc.content)
        tokens = self.tokenize(cleaned)
        tokens = self.remove_stopwords(tokens)
        tokens = self.stem_tokens(tokens)
        processed = " ".join(tokens)
        doc.processed_text = processed
        return processed

    def preprocess_all(self, documents: List[Document]) -> List[str]:
        return [self.preprocess_document(doc) for doc in documents]

    def vectorize_tfidf(self, processed_texts: List[str]) -> Tuple[np.ndarray, TfidfVectorizer]:
        """
        Vectorización TF-IDF.

        TF-IDF(t,d) = TF(t,d) × IDF(t)
        IDF(t) = log(N / df(t))
        """
        self._vectorizer = TfidfVectorizer(
            max_features=self.max_features,
            min_df=1,
            max_df=0.95,
            sublinear_tf=True,
        )
        matrix = self._vectorizer.fit_transform(processed_texts)
        return matrix.toarray(), self._vectorizer

    def get_feature_names(self) -> List[str]:
        if self._vectorizer is None:
            return []
        return list(self._vectorizer.get_feature_names_out())

    def process_documents(self, documents: List[Document]) -> Tuple[np.ndarray, List[str]]:
        """Pipeline completo: preprocesar + TF-IDF."""
        processed = self.preprocess_all(documents)
        vectors, _ = self.vectorize_tfidf(processed)
        return vectors, processed
