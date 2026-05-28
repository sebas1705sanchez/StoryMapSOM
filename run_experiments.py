#!/usr/bin/env python3
"""
Script de experimentación académica para StoryMap SOM.
Ejecutar en PC (no en móvil) para generar tablas comparativas.

Uso: python run_experiments.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from utils.file_loader import load_csv_file
from preprocessing.text_preprocessor import TextPreprocessor
from som.experiments import default_experiment_configs, run_experiments


def main():
    dataset = os.path.join(os.path.dirname(__file__), "datasets", "cuentos_demo.csv")
    docs = load_csv_file(dataset)
    print(f"Documentos cargados: {len(docs)}")

    preprocessor = TextPreprocessor()
    vectors, _ = preprocessor.process_documents(docs)
    print(f"Vectores TF-IDF: {vectors.shape}")

    configs = default_experiment_configs()
    print(f"\nEjecutando {len(configs)} experimentos...\n")

    report = run_experiments(vectors, configs)
    print(report.to_table())

    best = report.best_by_silhouette()
    fastest = report.fastest()
    print(f"\nMejor Silhouette: {best.config.name} ({best.silhouette:.4f})")
    print(f"Más rápido: {fastest.config.name} ({fastest.training_time:.2f}s)")


if __name__ == "__main__":
    main()
