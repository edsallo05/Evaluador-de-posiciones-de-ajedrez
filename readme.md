# Evaluador de posiciones de ajedrez con aprendizaje automático

**Autor:** Eduardo Alejandro Saqueiro López
**Asignatura:** Inteligencia Artificial

## Descripción

Proyecto académico que estima la ventaja de una posición de ajedrez, en peones, a partir de sus características. Dos modelos de regresión supervisada (árbol de decisión y K-Nearest Neighbors) se entrenan con evaluaciones de Stockfish procedentes de la base de datos pública de Lichess. La aplicación Streamlit permite jugar una partida, cargar un FEN y comparar la predicción de cada modelo con la evaluación de Stockfish.

Los modelos son evaluadores estáticos: no calculan jugadas ni detectan tácticas, y no pretenden sustituir a motores de ajedrez como Stockfish, que se usa solo como referencia.

## Estructura del proyecto

```
├── app.py                      # Interfaz Streamlit
├── extraer.py                  # Extrae la muestra del archivo de Lichess
├── requirements.txt            # Dependencias
├── README.md
├── src/
│   ├── features.py             # Extracción de características
│   ├── construir_dataset.py    # Genera data/dataset.csv desde la muestra
│   ├── train.py                # Entrenamiento, comparación y guardado de modelos
│   ├── utils.py                # Conversión y formato de evaluaciones
│   └── verificar_perspectiva.py
├── data/                       # Datos (ver "Reproducir el proyecto")
├── models/                     # Modelos entrenados (se generan con train.py)
└── results/resultados.csv      # Métricas en el conjunto de test
```

## Requisitos

- Python 3.10 o superior
- Windows (probado con PowerShell)
- Para la comparación con Stockfish: el ejecutable `stockfish.exe` (ver más abajo)

## Instalación

Desde la carpeta del proyecto:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Stockfish (opcional, para la comparación)

1. Descarga Stockfish desde [stockfishchess.org](https://stockfishchess.org/download/).
2. Descomprime el archivo y copia el ejecutable a la carpeta del proyecto con el nombre `stockfish.exe`.

Si no está presente, la aplicación funciona igualmente y solo muestra los modelos.

## Ejecución

Con el entorno activo y desde la carpeta del proyecto:

```powershell
streamlit run app.py
```

Se abrirá el navegador en `http://localhost:8501`. La aplicación funciona sin conexión a internet.

Para usarla necesitas `models/arbol.joblib` y `models/knn.joblib`. Si no existen, genéralos con el paso de entrenamiento.

## Reproducir el proyecto

1. **Obtener la muestra.** Descarga los primeros bytes del archivo de evaluaciones de Lichess (`lichess_db_eval.json.zst`, en [database.lichess.org](https://database.lichess.org/)) a `data/eval_parcial.json.zst`. Por ejemplo, con `curl.exe -r 0-314572799 -o data\eval_parcial.json.zst https://database.lichess.org/lichess_db_eval.json.zst` se obtienen unos 300 MB, suficientes para 200.000 posiciones.
2. **Extraer la muestra:** `python extraer.py`
3. **Construir el dataset:** `python src\construir_dataset.py`
4. **Entrenar y comparar modelos:** `python src\train.py`. Guarda los modelos en `models/` y las métricas en `results/resultados.csv`.
5. **Ejecutar la aplicación:** `streamlit run app.py`

Ejecuta siempre los comandos desde la carpeta raíz del proyecto.

## Metodología

- **Datos:** 200.000 posiciones de la muestra. Se usa la evaluación de mayor profundidad de cada posición.
- **Descarte:** se eliminan las posiciones con mate forzado (18.922) y se recortan las evaluaciones a ±1000 centipeones (±10 peones).
- **Conjunto final:** 181.078 posiciones, separadas en 80 % entrenamiento (144.862) y 20 % test (36.216), con `random_state=42`.
- **Características (10):** balance de material, movilidad de cada bando, control del centro, actividad de caballos, alfiles y torres, exposición del rey de cada bando y turno.
- **Modelos:** árbol de decisión (`max_depth=10`, `min_samples_leaf=5`) y KNN con escalado (`k=20`). Los hiperparámetros se eligen con validación cruzada de 3 particiones sobre el entrenamiento.
- **Referencia:** baseline que predice siempre la media, y Stockfish como evaluador de referencia.

## Resultados (conjunto de test)

| Modelo            | MAE (cp) | RMSE (cp) | R²    |
| ----------------- | -------- | --------- | ----- |
| Baseline (media)  | 115,1    | 239,7     | 0,000 |
| Árbol de decisión | 98,1     | 202,9     | 0,283 |
| KNN               | 95,3     | 193,5     | 0,348 |

## Limitaciones

- Solo usa 10 variables estáticas. No detecta tácticas, piezas colgadas ni combinaciones.
- Las posiciones con mate se excluyen del entrenamiento, así que las métricas no describen esos casos.
- Las evaluaciones se recortan a ±10 peones, y las métricas se calculan contra el valor recortado.
- La muestra procede de las primeras posiciones del archivo, no de una selección aleatoria de todo el conjunto.
- Stockfish es la referencia adoptada, no una verdad absoluta, y en la aplicación se usa con profundidad fija.

## Licencia y créditos

Las evaluaciones proceden de la base de datos pública de [Lichess](https://database.lichess.org/). Stockfish es un proyecto de código abierto con su propia licencia.
