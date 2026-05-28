"""Experimentación académica: comparación de parámetros SOM."""

import csv
import time
from dataclasses import dataclass, field
from typing import Dict, List

import numpy as np

from som.som_trainer import SOMTrainer


@dataclass
class ExperimentConfig:
    name: str
    rows: int
    cols: int
    learning_rate: float
    sigma: float
    iterations: int


@dataclass
class ExperimentResult:
    config: ExperimentConfig
    training_time: float
    quantization_error: float
    topographic_error: float
    silhouette: float
    davies_bouldin: float
    calinski_harabasz: float
    n_clusters: int


@dataclass
@dataclass
class ExperimentReport:
    results: List[ExperimentResult] = field(default_factory=list)

    def to_table(self) -> str:
        """Genera tabla comparativa para informe académico."""
        header = (
            f"{'Config':<20} {'Grid':<8} {'LR':<6} {'Iter':<6} "
            f"{'Tiempo(s)':<10} {'Q.Error':<10} {'T.Error':<10} "
            f"{'Silhouette':<12} {'DB Index':<10} {'Clusters':<8}"
        )
        lines = [header, "-" * len(header)]

        for r in self.results:
            c = r.config
            lines.append(
                f"{c.name:<20} {c.rows}x{c.cols:<5} {c.learning_rate:<6.2f} {c.iterations:<6} "
                f"{r.training_time:<10.2f} {r.quantization_error:<10.4f} {r.topographic_error:<10.4f} "
                f"{r.silhouette:<12.4f} {r.davies_bouldin:<10.4f} {r.n_clusters:<8}"
            )

        return "\n".join(lines)

    def save_txt(self, filepath: str) -> None:
        """Guarda la tabla comparativa en un archivo TXT."""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("Resultados de Experimentación — StoryMap SOM\n")
            f.write("=" * 60 + "\n\n")
            f.write(self.to_table())
            f.write("\n\n")

            if self.results:
                best = self.best_by_silhouette()
                fastest = self.fastest()
                lowest_qe = min(self.results, key=lambda r: r.quantization_error)

                f.write("Resumen automático\n")
                f.write("-" * 60 + "\n")
                f.write(
                    f"Mejor Silhouette: {best.config.name} "
                    f"({best.silhouette:.4f})\n"
                )
                f.write(
                    f"Menor error de cuantización: {lowest_qe.config.name} "
                    f"({lowest_qe.quantization_error:.4f})\n"
                )
                f.write(
                    f"Configuración más rápida: {fastest.config.name} "
                    f"({fastest.training_time:.2f}s)\n"
                )

    def save_csv(self, filepath: str) -> None:
        """Guarda los resultados de experimentación en formato CSV."""
        fieldnames = [
            "config",
            "rows",
            "cols",
            "learning_rate",
            "sigma",
            "iterations",
            "training_time",
            "quantization_error",
            "topographic_error",
            "silhouette",
            "davies_bouldin",
            "calinski_harabasz",
            "n_clusters",
        ]

        with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for r in self.results:
                c = r.config
                writer.writerow({
                    "config": c.name,
                    "rows": c.rows,
                    "cols": c.cols,
                    "learning_rate": c.learning_rate,
                    "sigma": c.sigma,
                    "iterations": c.iterations,
                    "training_time": round(r.training_time, 4),
                    "quantization_error": round(r.quantization_error, 6),
                    "topographic_error": round(r.topographic_error, 6),
                    "silhouette": round(r.silhouette, 6),
                    "davies_bouldin": round(r.davies_bouldin, 6),
                    "calinski_harabasz": round(r.calinski_harabasz, 6),
                    "n_clusters": r.n_clusters,
                })

    def best_by_silhouette(self) -> ExperimentResult:
        return max(self.results, key=lambda r: r.silhouette)

    def fastest(self) -> ExperimentResult:
        return min(self.results, key=lambda r: r.training_time)
    results: List[ExperimentResult] = field(default_factory=list)

    def to_table(self) -> str:
        """Genera tabla comparativa para informe académico."""
        header = (
            f"{'Config':<20} {'Grid':<8} {'LR':<6} {'Iter':<6} "
            f"{'Tiempo(s)':<10} {'Q.Error':<10} {'T.Error':<10} "
            f"{'Silhouette':<12} {'DB Index':<10} {'Clusters':<8}"
        )
        lines = [header, "-" * len(header)]

        for r in self.results:
            c = r.config
            lines.append(
                f"{c.name:<20} {c.rows}x{c.cols:<5} {c.learning_rate:<6.2f} {c.iterations:<6} "
                f"{r.training_time:<10.2f} {r.quantization_error:<10.4f} {r.topographic_error:<10.4f} "
                f"{r.silhouette:<12.4f} {r.davies_bouldin:<10.4f} {r.n_clusters:<8}"
            )
        return "\n".join(lines)
    
        def save_txt(self, filepath: str) -> None:
            """Guarda la tabla comparativa en un archivo TXT."""
            with open(filepath, "w", encoding="utf-8") as f:
                f.write("Resultados de Experimentación — StoryMap SOM\n")
                f.write("=" * 60 + "\n\n")
                f.write(self.to_table())
                f.write("\n\n")

                if self.results:
                    best = self.best_by_silhouette()
                    fastest = self.fastest()
                    lowest_qe = min(self.results, key=lambda r: r.quantization_error)

                    f.write("Resumen automático\n")
                    f.write("-" * 60 + "\n")
                    f.write(
                        f"Mejor Silhouette: {best.config.name} "
                        f"({best.silhouette:.4f})\n"
                    )
                    f.write(
                        f"Menor error de cuantización: {lowest_qe.config.name} "
                        f"({lowest_qe.quantization_error:.4f})\n"
                    )
                    f.write(
                        f"Configuración más rápida: {fastest.config.name} "
                        f"({fastest.training_time:.2f}s)\n"
                    )

    def save_csv(self, filepath: str) -> None:
        """Guarda los resultados de experimentación en formato CSV."""
        fieldnames = [
            "config",
            "rows",
            "cols",
            "learning_rate",
            "sigma",
            "iterations",
            "training_time",
            "quantization_error",
            "topographic_error",
            "silhouette",
            "davies_bouldin",
            "calinski_harabasz",
            "n_clusters",
        ]

        with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for r in self.results:
                c = r.config
                writer.writerow({
                    "config": c.name,
                    "rows": c.rows,
                    "cols": c.cols,
                    "learning_rate": c.learning_rate,
                    "sigma": c.sigma,
                    "iterations": c.iterations,
                    "training_time": round(r.training_time, 4),
                    "quantization_error": round(r.quantization_error, 6),
                    "topographic_error": round(r.topographic_error, 6),
                    "silhouette": round(r.silhouette, 6),
                    "davies_bouldin": round(r.davies_bouldin, 6),
                    "calinski_harabasz": round(r.calinski_harabasz, 6),
                    "n_clusters": r.n_clusters,
                })

    def best_by_silhouette(self) -> ExperimentResult:
        return max(self.results, key=lambda r: r.silhouette)

    def fastest(self) -> ExperimentResult:
        return min(self.results, key=lambda r: r.training_time)


def run_experiments(vectors: np.ndarray, configs: List[ExperimentConfig]) -> ExperimentReport:
    """Ejecuta múltiples configuraciones SOM y compara resultados."""
    report = ExperimentReport()

    for config in configs:
        trainer = SOMTrainer(
            rows=config.rows,
            cols=config.cols,
            learning_rate=config.learning_rate,
            sigma=config.sigma,
            iterations=config.iterations,
        )
        result = trainer.train(vectors)
        report.results.append(
            ExperimentResult(
                config=config,
                training_time=result.training_time,
                quantization_error=result.quantization_error,
                topographic_error=result.topographic_error,
                silhouette=result.metrics.get("silhouette", 0.0),
                davies_bouldin=result.metrics.get("davies_bouldin", float("inf")),
                calinski_harabasz=result.metrics.get("calinski_harabasz", 0.0),
                n_clusters=result.n_clusters,
            )
        )

    return report


def default_experiment_configs() -> List[ExperimentConfig]:
    """Configuraciones predefinidas para experimentación académica."""
    return [
        ExperimentConfig("SOM Pequeño", 5, 5, 0.5, 1.0, 300),
        ExperimentConfig("SOM Mediano", 8, 8, 0.5, 1.5, 500),
        ExperimentConfig("SOM Grande", 12, 12, 0.3, 2.0, 800),
        ExperimentConfig("LR Alto", 8, 8, 0.8, 1.5, 500),
        ExperimentConfig("LR Bajo", 8, 8, 0.1, 1.5, 500),
        ExperimentConfig("Pocas Iter", 8, 8, 0.5, 1.5, 200),
        ExperimentConfig("Muchas Iter", 8, 8, 0.5, 1.5, 1000),
    ]
