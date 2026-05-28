"""Utilidades para cargar documentos desde TXT y CSV."""

import csv
import os
from typing import List, Tuple

from models.document import Document


def load_txt_file(filepath: str) -> Document:
    """Carga un archivo TXT como un único documento."""
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        content = f.read().strip()
    title = os.path.splitext(os.path.basename(filepath))[0]
    return Document(id=title, title=title, content=content, source=filepath)


def load_txt_directory(directory: str) -> List[Document]:
    """Carga todos los archivos .txt de un directorio."""
    documents = []
    if not os.path.isdir(directory):
        return documents
    for filename in sorted(os.listdir(directory)):
        if filename.lower().endswith(".txt"):
            path = os.path.join(directory, filename)
            documents.append(load_txt_file(path))
    return documents


def load_csv_file(filepath: str, title_col: str = "title", text_col: str = "text") -> List[Document]:
    """
    Carga documentos desde CSV.
    Columnas esperadas: title, text (configurables).
    """
    documents = []
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader):
            title = row.get(title_col, f"Documento_{idx + 1}").strip()
            content = row.get(text_col, "").strip()
            if content:
                documents.append(
                    Document(
                        id=f"doc_{idx + 1}",
                        title=title,
                        content=content,
                        source=filepath,
                    )
                )
    return documents


def load_documents_from_path(filepath: str) -> Tuple[List[Document], str]:
    """
    Detecta el formato y carga documentos.
    Retorna (documentos, mensaje de estado).
    """
    if not os.path.exists(filepath):
        return [], f"Archivo no encontrado: {filepath}"

    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".txt":
        return [load_txt_file(filepath)], f"1 documento cargado desde TXT"
    if ext == ".csv":
        docs = load_csv_file(filepath)
        return docs, f"{len(docs)} documentos cargados desde CSV"
    return [], f"Formato no soportado: {ext}. Use .txt o .csv"
