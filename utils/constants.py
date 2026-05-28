"""Constantes globales de la aplicación StoryMap SOM."""

APP_NAME = "StoryMap SOM"
APP_VERSION = "1.0.0"

# Parámetros SOM por defecto (optimizados para móvil)
DEFAULT_SOM_ROWS = 8
DEFAULT_SOM_COLS = 8
DEFAULT_LEARNING_RATE = 0.5
DEFAULT_SIGMA = 1.5
DEFAULT_ITERATIONS = 500
DEFAULT_RANDOM_SEED = 42

# Límites recomendados para Android
MAX_DOCUMENTS_MOBILE = 50
MAX_FEATURES_TFIDF = 500
MIN_DOCUMENTS = 3

# Colores UI (tema oscuro académico)
COLOR_PRIMARY = (0.18, 0.49, 0.96, 1)
COLOR_SECONDARY = (0.12, 0.73, 0.65, 1)
COLOR_BACKGROUND = (0.07, 0.09, 0.15, 1)
COLOR_SURFACE = (0.12, 0.14, 0.22, 1)
COLOR_TEXT = (0.95, 0.95, 0.97, 1)
COLOR_ACCENT = (0.98, 0.55, 0.24, 1)
COLOR_ERROR = (0.91, 0.30, 0.24, 1)

# Paleta para clusters
CLUSTER_COLORS = [
    (0.26, 0.65, 0.96, 1),
    (0.98, 0.55, 0.24, 1),
    (0.12, 0.73, 0.65, 1),
    (0.91, 0.30, 0.24, 1),
    (0.61, 0.35, 0.71, 1),
    (0.99, 0.75, 0.18, 1),
    (0.40, 0.80, 0.40, 1),
    (0.85, 0.45, 0.65, 1),
]
