"""Modelo de resultados del entrenamiento SOM."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np


@dataclass
class SOMResult:
    """Almacena todos los artefactos del entrenamiento SOM."""

    som_grid: Tuple[int, int]
    learning_rate: float
    sigma: float
    iterations: int
    training_time: float
    weights: Optional[np.ndarray] = None
    bmu_positions: List[Tuple[int, int]] = field(default_factory=list)
    cluster_labels: List[int] = field(default_factory=list)
    cluster_keywords: Dict[int, List[str]] = field(default_factory=dict)
    neuron_clusters: Optional[np.ndarray] = None
    u_matrix: Optional[np.ndarray] = None
    hit_map: Optional[np.ndarray] = None
    quantization_error: float = 0.0
    topographic_error: float = 0.0
    metrics: Dict[str, float] = field(default_factory=dict)
    convergence_history: List[float] = field(default_factory=list)

    @property
    def n_clusters(self) -> int:
        return len(set(self.cluster_labels)) if self.cluster_labels else 0
