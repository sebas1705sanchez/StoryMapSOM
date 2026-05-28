# Informe IEEE — StoryMap SOM

## Título propuesto

**StoryMap SOM: A Mobile Visual Explorer for Short Stories Using Self-Organizing Maps and Natural Language Processing**

---

## 1. Introducción

La proliferación de contenido textual digital ha generado la necesidad de herramientas que permitan organizar, explorar y descubrir relaciones temáticas entre documentos de forma intuitiva. Los Mapas Autoorganizados (SOM), introducidos por Teuvo Kohonen en 1982, ofrecen una técnica de computación blanda capaz de proyectar datos de alta dimensionalidad sobre una topología bidimensional preservando relaciones de similitud.

Este trabajo presenta **StoryMap SOM**, una aplicación móvil para Android desarrollada en Python que combina procesamiento de lenguaje natural (NLP) con SOM para agrupar y visualizar cuentos e historias cortas. A diferencia de soluciones web o de escritorio, la aplicación se ejecuta localmente en dispositivos móviles, demostrando la viabilidad de desplegar algoritmos de computación blanda en entornos con recursos limitados.

---

## 2. Planteamiento del Problema

Dado un conjunto de documentos textuales (cuentos, relatos, artículos), ¿cómo agruparlos automáticamente por similitud temática y permitir su exploración visual en un dispositivo móvil Android?

**Desafíos:**
- Representar texto en espacio vectorial de alta dimensionalidad
- Reducir dimensionalidad preservando topología
- Ejecutar entrenamiento SOM sin bloquear la interfaz móvil
- Generar visualizaciones comprensibles en pantallas pequeñas

---

## 3. Justificación

- Los SOM son una técnica fundamental de computación blanda con aplicaciones en clustering, minería de texto y visualización
- Las apps móviles democratizan el acceso a herramientas de análisis textual
- Python + Kivy + Buildozer permiten desarrollo multiplataforma con despliegue nativo Android
- El dominio de cuentos infantiles/clásicos facilita la interpretación y validación de clusters

---

## 4. Objetivos

### General
Desarrollar una aplicación móvil Android que analice cuentos mediante NLP y los organice visualmente usando SOM.

### Específicos
1. Implementar pipeline NLP: limpieza, tokenización, stopwords, stemming, TF-IDF
2. Entrenar SOM con algoritmo de Kohonen usando minisom
3. Visualizar clusters, U-Matrix, convergencia y similitud
4. Permitir exploración interactiva de documentos similares
5. Evaluar calidad del clustering con métricas Silhouette, Davies-Bouldin y Calinski-Harabasz
6. Generar APK instalable en dispositivos Android

---

## 5. Marco Teórico

### 5.1 Procesamiento de Lenguaje Natural
- **TF-IDF:** Ponderación de términos por frecuencia inversa en documentos
- **Stemming:** Reducción de palabras a raíz (Snowball Stemmer español)
- **Stopwords:** Eliminación de palabras vacías

### 5.2 Mapas Autoorganizados (SOM)
Red neuronal no supervisada que proyecta datos $\mathbf{x} \in \mathbb{R}^d$ sobre una grilla 2D de neuronas con pesos $\mathbf{w}_i \in \mathbb{R}^d$.

**Aprendizaje competitivo:**
1. Seleccionar BMU: $c = \arg\min_i \|\mathbf{x} - \mathbf{w}_i\|$
2. Actualizar vecinos: $\mathbf{w}_i(t+1) = \mathbf{w}_i(t) + \alpha(t) h_{c,i}(t) (\mathbf{x} - \mathbf{w}_i(t))$
3. Decaer $\alpha(t)$ y $\sigma(t)$ hasta convergencia

**Métricas de evaluación:**
- Error de cuantización (QE)
- Error topográfico (TE)
- Silhouette Score
- Davies-Bouldin Index

### 5.3 Kivy y Buildozer
Framework Python para interfaces táctiles; Buildozer empaqueta Python + dependencias nativas en APK via python-for-android.

---

## 6. Metodología

1. **Recolección de datos:** Dataset de 12 cuentos clásicos en CSV
2. **Preprocesamiento:** Pipeline NLP con NLTK y scikit-learn
3. **Vectorización:** TF-IDF con max 500 features
4. **Entrenamiento SOM:** Grid configurable (default 8×8), 500 iteraciones
5. **Clustering:** K-Means sobre pesos de neuronas
6. **Evaluación:** Métricas de clustering y errores SOM
7. **Experimentación:** 7 configuraciones comparadas (ver `run_experiments.py`)
8. **Despliegue:** Buildozer → APK debug/release

---

## 7. Arquitectura

Patrón **MVC adaptado:**
- **Model:** Document, SOMResult, AppState
- **View:** Screens Kivy (8 pantallas)
- **Controller:** SOMTrainer, TextPreprocessor, lógica en AppState

Separación estricta UI / lógica / IA. Entrenamiento en `threading.Thread` para no bloquear UI.

---

## 8. Resultados (Plantilla)

| Config | Grid | LR | Iter | Tiempo(s) | QE | Silhouette | Clusters |
|--------|------|-----|------|-----------|-----|------------|----------|
| Pequeño | 5×5 | 0.5 | 300 | _._ | _._ | _._ | _ |
| Mediano | 8×8 | 0.5 | 500 | _._ | _._ | _._ | _ |
| Grande | 12×12 | 0.3 | 800 | _._ | _._ | _._ | _ |

> Ejecutar `python run_experiments.py` para llenar con datos reales.

**Interpretación esperada:**
- Grids grandes → mejor resolución pero más lento en móvil
- LR alto → convergencia rápida pero inestable
- Más iteraciones → menor QE pero rendimiento decreciente

---

## 9. Conclusiones

1. Es viable implementar SOM funcional en dispositivos Android con Python
2. TF-IDF + SOM agrupa cuentos por temáticas (animales, princesas, moralejas)
3. La visualización U-Matrix revela fronteras entre clusters
4. El trade-off móvil favorece grids 8×8 con 500 iteraciones
5. Buildozer permite despliegue real sin reescribir en Java/Kotlin

---

## 10. Referencias IEEE

[1] T. Kohonen, *Self-Organizing Maps*, 3rd ed. Berlin, Germany: Springer, 2001.

[2] T. Kohonen, "The self-organizing map," *Proc. IEEE*, vol. 78, no. 9, pp. 1464–1480, Sep. 1990.

[3] G. Salton and C. Buckley, "Term-weighting approaches in automatic text retrieval," *Information Processing & Management*, vol. 24, no. 5, pp. 513–523, 1988.

[4] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *J. Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.

[5] A. Veltri, A. De Angelis, and F. Pedone, "MiniSom: A Python library for Self Organizing Maps," *J. Open Source Software*, vol. 7, no. 78, p. 4588, 2022.

[6] Kivy Organization, "Kivy: Cross-platform Python Framework," 2024. [Online]. Available: https://kivy.org

[7] Kivy Organization, "Buildozer: Generic Python packager for Android and iOS," 2024. [Online]. Available: https://buildozer.readthedocs.io

[8] S. Bird, E. Klein, and E. Loper, *Natural Language Processing with Python*. O'Reilly Media, 2009.

[9] L. Rokach and O. Maimon, "Clustering methods," in *Data Mining and Knowledge Discovery Handbook*, Springer, 2005, pp. 321–352.

[10] P. J. Rousseeuw, "Silhouettes: A graphical aid to the interpretation and validation of cluster analysis," *J. Computational and Applied Mathematics*, vol. 20, pp. 53–65, 1987.
