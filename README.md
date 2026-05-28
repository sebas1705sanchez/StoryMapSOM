# StoryMap SOM — Explorador Visual de Cuentos

**Proyecto universitario de Computación Blanda**

Aplicación móvil Android desarrollada con **Python + Kivy + Buildozer** que analiza cuentos mediante **NLP** y los organiza visualmente usando **Mapas Autoorganizados (SOM)**.

---

## Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────┐
│                    CAPA DE PRESENTACIÓN (Kivy)           │
│  Splash → Home → Documents → Training → Visualization   │
│         → Explore → Metrics → Settings                   │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│                 CAPA DE ESTADO (AppState)                │
│         Singleton — datos compartidos entre pantallas    │
└────────────────────────┬────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        ▼                ▼                ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ Preprocessing│ │  SOM Trainer │ │ Visualization│
│  NLP/TF-IDF  │ │   minisom    │ │  matplotlib  │
└──────────────┘ └──────────────┘ └──────────────┘
```

### Flujo de datos

1. **Carga** → Documentos TXT/CSV
2. **NLP** → Limpieza → Tokenización → Stopwords → Stemming → TF-IDF
3. **SOM** → Entrenamiento Kohonen → BMU → Clustering
4. **Visualización** → U-Matrix, Hit Map, Convergencia, Similitud
5. **Exploración** → Documentos similares, grupos temáticos

---

## Estructura del Proyecto

```
StoryMapSOM/
├── main.py                    # Punto de entrada Kivy
├── run_experiments.py         # Experimentación académica (PC)
├── screens/                   # UI móvil (8 pantallas)
├── models/                    # Document, SOMResult, AppState
├── preprocessing/             # Pipeline NLP
├── som/                       # Entrenamiento SOM + experimentos
├── visualization/             # Gráficos compatibles Android
├── utils/                     # Constantes, métricas, carga archivos
├── datasets/                  # Dataset demo de cuentos
├── docs/                      # Informe IEEE, presentación
├── assets/                    # Iconos (opcional)
├── requirements.txt
├── buildozer.spec
└── README.md
```

---

## Instalación (Desarrollo en PC)

### Requisitos

- Python 3.10+
- pip

### Pasos

```bash
cd StoryMapSOM
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt')"
python main.py
```

---

## Generar APK para Android

> **Importante:** Buildozer requiere **Linux** (Ubuntu recomendado) o **WSL2** en Windows.

### 1. Instalar dependencias (Ubuntu/WSL)

```bash
sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip \
    autoconf libtool pkg-config zlib1g-dev libncurses5-dev \
    libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev

pip install buildozer cython
```

### 2. Instalar Android SDK/NDK

Buildozer descarga automáticamente SDK y NDK en el primer build.

### 3. Compilar APK

```bash
cd StoryMapSOM
buildozer android debug
```

El APK se genera en: `bin/storymapsom-1.0.0-arm64-v8a-debug.apk`

### 4. Instalar en dispositivo

```bash
adb install bin/storymapsom-1.0.0-arm64-v8a-debug.apk
```

### 5. APK release (firmado)

```bash
buildozer android release
jarsigner -verbose -sigalg SHA256withRSA -digestalg SHA-256 \
    -keystore my.keystore bin/storymapsom-1.0.0-arm64-v8a-release-unsigned.apk alias_name
```

---

## Uso de la App

1. **Cargar Documentos** → "Cargar Dataset Demo" (12 cuentos incluidos)
2. **Configuración SOM** → Ajustar grid, learning rate, iteraciones
3. **Entrenar SOM** → Iniciar entrenamiento (corre en hilo separado)
4. **Ver Mapa SOM** → Visualizaciones: clusters, U-Matrix, convergencia
5. **Explorar** → Seleccionar cuento, ver similares y grupo temático
6. **Métricas** → QE, TE, Silhouette, Davies-Bouldin

---

## Fundamento Matemático del SOM

### Best Matching Unit (BMU)

$$c = \arg\min_i \|x(t) - w_i(t)\|$$

### Función de vecindad gaussiana

$$h_{c,i}(t) = \exp\left(-\frac{\|r_c - r_i\|^2}{2\sigma^2(t)}\right)$$

### Actualización de pesos

$$w_i(t+1) = w_i(t) + \alpha(t) \cdot h_{c,i}(t) \cdot (x(t) - w_i(t))$$

### Decaimiento

$$\alpha(t) = \alpha_0 \cdot e^{-t/\tau_\alpha}, \quad \sigma(t) = \sigma_0 \cdot e^{-t/\tau_\sigma}$$

---

## Experimentación

```bash
python run_experiments.py
```

Compara: grid pequeño vs grande, learning rates, iteraciones.

---

## Errores Comunes Buildozer

| Error | Solución |
|-------|----------|
| `command failed: ./distribute.sh` | Instalar dependencias del sistema (libffi, openssl) |
| `SDK license not accepted` | `yes \| buildozer android update` |
| `Out of memory` | Reducir `android.archs` a solo `arm64-v8a` |
| NLTK data missing | Incluir stopwords en assets o descargar en primer uso |
| App crash al entrenar | Reducir iteraciones y tamaño del grid |

---

## Distribución de Tareas (Grupo)

| Integrante | Responsabilidad |
|------------|-----------------|
| 1 | NLP + Preprocesamiento + Dataset |
| 2 | SOM + Métricas + Experimentación |
| 3 | UI Kivy + Visualización |
| 4 | Buildozer + APK + Informe IEEE |

---

## Referencias

1. T. Kohonen, "Self-Organizing Maps," *Springer*, 2001.
2. T. Kohonen, "The Self-Organizing Map," *Proc. IEEE*, vol. 78, no. 9, 1990.
3. A. V. Aho and M. J. Corasick, "Efficient String Matching," *Comm. ACM*, 1975.
4. F. Pedregosa et al., "Scikit-learn: Machine Learning in Python," *JMLR*, 2011.
5. Kivy Team, "Kivy: Cross-platform Python Framework," https://kivy.org, 2024.

---

## Licencia

Proyecto académico — Uso educativo.
