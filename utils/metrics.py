"""Métricas de evaluación del clustering SOM."""

from typing import Dict, List, Tuple

import numpy as np
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score


def compute_clustering_metrics(
    vectors: np.ndarray,
    labels: List[int],
) -> Dict[str, float]:
    """
    Calcula métricas de calidad del clustering.

    - Silhouette: [-1, 1], mayor es mejor
    - Davies-Bouldin: menor es mejor
    - Calinski-Harabasz: mayor es mejor
    """
    unique_labels = set(labels)
    n_clusters = len(unique_labels)

    if n_clusters < 2 or len(vectors) < n_clusters + 1:
        return {
            "silhouette": 0.0,
            "davies_bouldin": float("inf"),
            "calinski_harabasz": 0.0,
            "n_clusters": n_clusters,
        }

    return {
        "silhouette": float(silhouette_score(vectors, labels)),
        "davies_bouldin": float(davies_bouldin_score(vectors, labels)),
        "calinski_harabasz": float(calinski_harabasz_score(vectors, labels)),
        "n_clusters": n_clusters,
    }


def compute_quantization_error(som, vectors: np.ndarray) -> float:
    """Error de cuantización: distancia promedio al BMU."""
    errors = []
    for vec in vectors:
        bmu = som.winner(vec)
        weights = som.get_weights()[bmu]
        errors.append(np.linalg.norm(vec - weights))
    return float(np.mean(errors))


def compute_topographic_error(som, vectors: np.ndarray) -> float:
    """
    Error topográfico: proporción de vectores cuyo segundo BMU
    no es vecino del primero en el mapa.
    """
    if len(vectors) == 0:
        return 0.0

    errors = 0
    for vec in vectors:
        activations = som.activate(vec)
        flat = activations.flatten()
        bmu_idx = np.argmin(flat)
        bmu_pos = np.unravel_index(bmu_idx, activations.shape)

        flat_copy = flat.copy()
        flat_copy[bmu_idx] = np.inf
        second_idx = np.argmin(flat_copy)
        second_pos = np.unravel_index(second_idx, activations.shape)

        if not _are_neighbors(bmu_pos, second_pos, som.get_weights().shape[:2]):
            errors += 1

    return errors / len(vectors)


def _are_neighbors(pos1: Tuple[int, int], pos2: Tuple[int, int], grid_shape: Tuple[int, int]) -> bool:
    """Verifica si dos posiciones son vecinas en el mapa (incluye diagonal)."""
    r1, c1 = pos1
    r2, c2 = pos2
    return abs(r1 - r2) <= 1 and abs(c1 - c2) <= 1
