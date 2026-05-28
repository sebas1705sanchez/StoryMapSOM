# Guía de Datasets para StoryMap SOM

## Datasets Recomendados

| Dataset | Tamaño ideal | Formato | Fuente |
|---------|-------------|---------|--------|
| Cuentos clásicos | 10-50 docs | CSV/TXT | Incluido (`cuentos_demo.csv`) |
| Project Gutenberg (español) | 20-100 docs | TXT | gutenberg.org |
| WikiShorts / relatos cortos | 30-80 docs | CSV | Crear manualmente |
| Noticias cortas | 50-200 docs | CSV | Kaggle News |

## Tamaño Recomendado para Móvil

- **Documentos:** 10-50 (máximo 50 en Android)
- **Palabras por documento:** 100-2000
- **Features TF-IDF:** 200-500
- **Grid SOM:** 5×5 a 10×10

## Formato Ideal CSV

```csv
title,text
Título del cuento,"Contenido completo del cuento aquí..."
```

## Formato TXT

Un archivo `.txt` por cuento. El nombre del archivo = título.

## Preparación

1. Eliminar caracteres especiales y encoding inconsistente (usar UTF-8)
2. Unificar idioma (español recomendado)
3. Remover textos duplicados
4. Verificar mínimo 3 documentos

## Limpieza (automática en la app)

1. Minúsculas
2. Eliminar URLs y números
3. Eliminar puntuación
4. Tokenización
5. Stopwords (español)
6. Stemming (Snowball)

## Cómo agregar tu propio dataset

1. Crear CSV en `datasets/mi_dataset.csv`
2. Copiar estructura de `cuentos_demo.csv`
3. Modificar `documents_screen.py` para cargar tu archivo, o renombrar

## Optimización Móvil

- Menos documentos = entrenamiento más rápido
- Reducir `max_features` en TF-IDF (300 en lugar de 500)
- Grid 6×6 para datasets pequeños (<15 docs)
- 300 iteraciones suficientes para demo en vivo
