# Presentación Final — StoryMap SOM

## Pitch Tecnológico (30 segundos)

> "StoryMap SOM es una app Android que lee cuentos, los entiende con inteligencia artificial y los organiza en un mapa visual donde los relatos similares quedan juntos. Imaginen un GPS de historias: usted toca un cuento y la app le muestra cuáles son parecidos y por qué. Todo corre en el celular, sin internet, usando Mapas Autoorganizados — una técnica de computación blanda inventada por Kohonen."

---

## Discurso Técnico (5 minutos)

### 1. Problema (30s)
Tenemos muchos textos y queremos descubrir cuáles son similares sin leerlos todos manualmente.

### 2. Solución (1min)
- Convertimos cada cuento en un vector numérico con TF-IDF
- Entrenamos un SOM que proyecta esos vectores en un mapa 2D
- Documentos similares caen en la misma zona del mapa

### 3. Demo en vivo (2min)
1. Abrir app → Cargar dataset demo
2. Configurar SOM (8×8)
3. Entrenar → mostrar barra de progreso
4. Ver mapa de clusters y U-Matrix
5. Explorar "Caperucita Roja" → ver similares

### 4. SOM explicado simple (1min)
> "El SOM es como organizar libros en una estantería gigante. Cada estante es una neurona. Cuando llega un cuento nuevo, busca el estante más parecido (BMU) y ajusta ese estante y los vecinos para parecerse más al cuento. Después de muchas repeticiones, cuentos parecidos terminan en la misma zona."

### 5. Resultados (30s)
- 12 cuentos agrupados en clusters temáticos
- Métricas: Silhouette, error de cuantización
- APK funcional en Android

---

## Storytelling para Exposición

**Analogía del mapa del tesoro:**
"Cada cuento es un tesoro escondido. El SOM dibuja un mapa donde los tesoros parecidos están cerca. La Caperucita y Hansel y Gretel están cerca porque ambos tienen bosques, lobos y peligro. Aladino y el Mago de Oz están en otra zona: aventuras mágicas en tierras lejanas."

---

## Preguntas del Profesor — Respuestas

**¿Por qué SOM y no K-Means directo?**
> K-Means no preserva topología. El SOM mantiene la estructura: si dos documentos son similares, sus neuronas BMU estarán vecinas en el mapa.

**¿Por qué Kivy y no Flutter/React Native?**
> El curso requiere Python. Kivy + Buildozer es la ruta estándar para apps Android con Python puro.

**¿Funciona sin internet?**
> Sí, todo el procesamiento es local en el dispositivo.

**¿Qué pasa con textos largos?**
> TF-IDF limita a 500 features. Para textos muy largos se recomienda truncar o usar extractos.

**¿Cómo validan el clustering?**
> Silhouette Score, Davies-Bouldin, inspección visual de U-Matrix, y verificación manual de grupos temáticos.

---

## Checklist Demo

- [ ] Celular cargado (>50% batería)
- [ ] APK instalado y probado antes
- [ ] Dataset demo precargado
- [ ] Parámetros SOM configurados (8×8, 500 iter)
- [ ] Capturas de pantalla de respaldo (por si falla en vivo)
- [ ] Laptop con experimentos ejecutados para mostrar tabla
