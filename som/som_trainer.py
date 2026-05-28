"""Entrenamiento y análisis de Mapas Autoorganizados (SOM)."""

import time
from typing import Dict, List, Optional, Tuple

import numpy as np
from minisom import MiniSom
from sklearn.cluster import KMeans

from models.document import Document
from models.som_result import SOMResult
from utils.constants import DEFAULT_RANDOM_SEED
from utils.metrics import (
    compute_clustering_metrics,
    compute_quantization_error,
    compute_topographic_error,
)


class SOMTrainer:
    """
    Entrenador SOM basado en minisom.

    Algoritmo de Kohonen:
    1. Inicializar pesos w_ij ∈ R^d
    2. Para cada muestra x(t):
       a) BMU: c = argmin_i ||x(t) - w_i||
       b) Actualizar vecinos: w_i(t+1) = w_i(t) + α(t)·h_ci(t)·(x(t) - w_i(t))
       c) h_ci(t) = exp(-||r_i - r_c||² / 2σ²(t))
    3. Decaer α(t) y σ(t) hasta convergencia
    """

    def __init__(
        self,
        rows: int = 8,
        cols: int = 8,
        learning_rate: float = 0.5,
        sigma: float = 1.5,
        iterations: int = 500,
        random_seed: int = DEFAULT_RANDOM_SEED,
    ):
        self.rows = rows
        self.cols = cols
        self.learning_rate = learning_rate
        self.sigma = sigma
        self.iterations = iterations
        self.random_seed = random_seed
        self._som: Optional[MiniSom] = None

    def train(
        self,
        vectors: np.ndarray,
        feature_names: Optional[List[str]] = None,
        progress_callback=None,
    ) -> SOMResult:
        """
        Entrena el SOM y retorna resultados completos.

        progress_callback(iteration, total, q_error) para UI móvil.
        """
        start_time = time.time()
        input_dim = vectors.shape[1]

        self._som = MiniSom(
            x=self.rows,
            y=self.cols,
            input_len=input_dim,
            sigma=self.sigma,
            learning_rate=self.learning_rate,
            random_seed=self.random_seed,
            neighborhood_function="gaussian",
        )

        self._som.random_weights_init(vectors)
        convergence_history = []

        for i in range(self.iterations):
            self._som.train([vectors[j] for j in range(len(vectors))], 1, verbose=False)
            q_error = compute_quantization_error(self._som, vectors)
            convergence_history.append(q_error)

            if progress_callback and (i % max(1, self.iterations // 20) == 0 or i == self.iterations - 1):
                progress_callback(i + 1, self.iterations, q_error)

        bmu_positions = [self._som.winner(vec) for vec in vectors]
        neuron_clusters = self._cluster_neurons()
        doc_cluster_labels = [
            int(neuron_clusters[bmu[0], bmu[1]]) for bmu in bmu_positions
        ]
        cluster_keywords = self._extract_cluster_keywords(
            vectors=vectors,
            labels=doc_cluster_labels,
            feature_names=feature_names,
            top_n=6,
        )
        u_matrix = self._compute_u_matrix()
        hit_map = self._compute_hit_map(bmu_positions)

        qe = compute_quantization_error(self._som, vectors)
        te = compute_topographic_error(self._som, vectors)
        metrics = compute_clustering_metrics(vectors, doc_cluster_labels)

        training_time = time.time() - start_time

        return SOMResult(
            som_grid=(self.rows, self.cols),
            learning_rate=self.learning_rate,
            sigma=self.sigma,
            iterations=self.iterations,
            training_time=training_time,
            weights=self._som.get_weights().copy(),
            bmu_positions=bmu_positions,
            cluster_labels=doc_cluster_labels,
            cluster_keywords=cluster_keywords,
            neuron_clusters=neuron_clusters,
            u_matrix=u_matrix,
            hit_map=hit_map,
            quantization_error=qe,
            topographic_error=te,
            metrics=metrics,
            convergence_history=convergence_history,
        )

    def _cluster_neurons(self) -> np.ndarray:
        """Agrupa neuronas del SOM con K-Means sobre pesos. Retorna grid 2D."""
        weights = self._som.get_weights()
        flat_weights = weights.reshape(-1, weights.shape[-1])
        n_clusters = min(max(2, int(np.sqrt(self.rows * self.cols))), len(flat_weights))
        kmeans = KMeans(n_clusters=n_clusters, random_state=self.random_seed, n_init=10)
        neuron_clusters = kmeans.fit_predict(flat_weights)
        return neuron_clusters.reshape(self.rows, self.cols)

    def _compute_u_matrix(self) -> np.ndarray:
        """Matriz-U: distancia promedio entre vecinos (visualiza clusters)."""
        weights = self._som.get_weights()
        u_matrix = np.zeros((self.rows, self.cols))

        for i in range(self.rows):
            for j in range(self.cols):
                neighbors = []
                for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    ni, nj = i + di, j + dj
                    if 0 <= ni < self.rows and 0 <= nj < self.cols:
                        dist = np.linalg.norm(weights[i, j] - weights[ni, nj])
                        neighbors.append(dist)
                u_matrix[i, j] = np.mean(neighbors) if neighbors else 0.0

        return u_matrix

    def _compute_hit_map(self, bmu_positions: List[Tuple[int, int]]) -> np.ndarray:
        """Mapa de frecuencia: cuántos documentos caen en cada neurona."""
        hit_map = np.zeros((self.rows, self.cols))
        for pos in bmu_positions:
            hit_map[pos[0], pos[1]] += 1
        return hit_map
    
    def _extract_cluster_keywords(
        self,
        vectors: np.ndarray,
        labels: List[int],
        feature_names: Optional[List[str]],
        top_n: int = 6,
    ) -> Dict[int, List[str]]:
        """
        Extrae palabras clave por cluster usando el promedio TF-IDF.

        Para cada cluster:
        1. Toma los documentos pertenecientes al cluster.
        2. Calcula el promedio TF-IDF de sus términos.
        3. Selecciona las palabras con mayor peso promedio.
        """
        if feature_names is None or len(feature_names) == 0:
            return {}

        vectors = np.asarray(vectors)

        if vectors.ndim != 2:
            return {}

        if len(feature_names) != vectors.shape[1]:
            return {}

        labels_array = np.asarray(labels)
        keywords_by_cluster: Dict[int, List[str]] = {}

        for cluster_id in sorted(set(labels)):
            indices = np.where(labels_array == cluster_id)[0]

            if len(indices) == 0:
                keywords_by_cluster[int(cluster_id)] = []
                continue

            cluster_vectors = vectors[indices]
            mean_scores = np.mean(cluster_vectors, axis=0)

            top_indices = np.argsort(mean_scores)[::-1]

            keywords = []
            for idx in top_indices:
                score = mean_scores[idx]

                if score <= 0:
                    continue

                word = feature_names[int(idx)]

                if word not in keywords:
                    keywords.append(word)

                if len(keywords) >= top_n:
                    break

            keywords_by_cluster[int(cluster_id)] = keywords

        return keywords_by_cluster

    def assign_documents(self, documents: List[Document], result: SOMResult) -> None:
        """Asigna BMU y cluster a cada documento."""
        for doc, bmu, cluster in zip(documents, result.bmu_positions, result.cluster_labels):
            doc.bmu_position = bmu
            doc.cluster_id = cluster

    def find_similar_documents(
        self,
        target_idx: int,
        vectors: np.ndarray,
        top_k: int = 3,
    ) -> List[Tuple[int, float]]:
        """Encuentra documentos más similares por distancia coseno."""
        target = vectors[target_idx]
        norm_target = np.linalg.norm(target)
        if norm_target == 0:
            return []

        similarities = []
        for i, vec in enumerate(vectors):
            if i == target_idx:
                continue
            norm_vec = np.linalg.norm(vec)
            if norm_vec == 0:
                continue
            sim = np.dot(target, vec) / (norm_target * norm_vec)
            similarities.append((i, float(sim)))

        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]

    @property
    def som(self) -> Optional[MiniSom]:
        return self._som
