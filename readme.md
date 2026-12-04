# Evaluador de posiciones de ajedrez con aprendizaje automático

**Autor:** Eduardo Alejandro Salgueiro López
**Asignatura:** Inteligencia Artificial

## Descripción

Proyecto académico que estima la ventaja de una posición de ajedrez, expresada en peones y desde el punto de vista de las blancas, a partir de características calculadas sobre el tablero. Dos modelos de regresión supervisada, un árbol de decisión y K-Nearest Neighbors (KNN), se entrenan con evaluaciones de Stockfish procedentes de la base de datos pública de Lichess.

La aplicación Streamlit permite jugar una posición escribiendo jugadas o cargando un FEN, y compara la predicción de cada modelo con la evaluación de Stockfish.

Los modelos son evaluadores estáticos: no calculan jugadas ni detectan tácticas, y no pretenden sustituir a ningún motor de ajedrez. Stockfish se usa únicamente como referencia.

## Estructura del proyecto

```
├── app.py                        # Interfaz Streamlit
├── extraer.py                    # Extrae la muestra del archivo de Lichess
├── requirements.txt              # Dependencias
├── README.md
├── src/
│   ├── features.py               # Extracción de las doce características
│   ├── construir_dataset.py      # Genera data/dataset.csv desde la muestra
│   ├── train.py                  # Entrenamiento, comparación y guardado de modelos
│   ├── utils.py                  # Conversión y formato de evaluaciones
│   └── verificar_perspectiva.py  # Comprobación del signo de la evaluación
├── data/                         # Datos (ver "Reproducir el proyecto")
├── models/                       # Modelos entrenados (se generan con train.py)
└── results/resultados.csv        # Métricas en el conjunto de test
```

## Requisitos

- Python 3.10 o superior
- Probado en Windows con PowerShell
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

## Ejecución de la aplicación

Con el entorno activo y desde la carpeta del proyecto:

```powershell
streamlit run app.py
```

Se abrirá el navegador en `http://localhost:8501`. La aplicación funciona sin conexión a internet, siempre que los modelos estén generados y, si se quiere la referencia, `stockfish.exe` esté en la carpeta del proyecto.

En la aplicación se puede:

- Escribir jugadas en notación SAN (`e4`, `Nf3`, `O-O`) o UCI (`e2e4`). La guía de notación está en un desplegable.
- Cargar cualquier posición mediante su FEN.
- Ver la lista de jugadas legales.
- Ver la predicción de cada modelo y la evaluación de Stockfish en peones.

## Reproducir el proyecto

Ejecuta los comandos desde la carpeta raíz del proyecto.

1. **Obtener la muestra.** Descarga los primeros bytes del archivo de evaluaciones de Lichess (`lichess_db_eval.json.zst`, disponible en [database.lichess.org](https://database.lichess.org/)). Comprueba antes que el servidor responde con `accept-ranges: bytes`. Después:

   ```powershell
   curl.exe -r 0-314572799 -o data\eval_parcial.json.zst https://database.lichess.org/lichess_db_eval.json.zst
   ```

   Son unos 300 MB, suficientes para 200.000 posiciones.

2. **Extraer la muestra:** `python extraer.py`
3. **Construir el dataset:** `python src\construir_dataset.py`
4. **Entrenar y comparar los modelos:** `python src\train.py`. Guarda los modelos en `models/` y las métricas en `results/resultados.csv`.
5. **Ejecutar la aplicación:** `streamlit run app.py`

El archivo completo de Lichess pesa unos 21 GB, por lo que no es necesario descargarlo entero para reproducir el proyecto.

## Metodología

- **Datos:** 200.000 posiciones de la muestra. De cada posición se usa la evaluación de mayor profundidad y su primera línea principal.
- **Descarte:** se eliminan las posiciones con mate forzado (18.922, el 9,5 %), porque un mate no es un valor en centipeones y las características no lo detectan.
- **Recorte:** las evaluaciones se limitan a ±1000 centipeones (±10 peones) para que las posiciones extremas no dominen el entrenamiento.
- **Conjunto final:** 181.078 posiciones, separadas en 80 % entrenamiento (144.862) y 20 % test (36.216), con `random_state=42`.
- **Perspectiva:** las evaluaciones están expresadas desde las blancas. Se comprobó con la correlación entre material y evaluación, que es positiva tanto con turno de blancas (0,381) como con turno de negras (0,282).
- **Características (12):**
  - `material`: diferencia de valor material entre ambos bandos.
  - `movilidad_blancas` y `movilidad_negras`: número de jugadas legales de cada bando.
  - `centro_blancas` y `centro_negras`: ataques de cada bando sobre d4, d5, e4 y e5.
  - `actividad_blancas` y `actividad_negras`: casillas atacadas por caballos, alfiles y torres.
  - `rey_expuesto_blancas` y `rey_expuesto_negras`: casillas junto al rey atacadas por el rival.
  - `piezas_colgadas_blancas` y `piezas_colgadas_negras`: valor de las piezas atacadas por el rival y sin defensa suficiente, o atacadas por una pieza de menor valor.
  - `turno_blancas`: 1 si mueven blancas, 0 si mueven negras.
- **Modelos:**
  - Árbol de decisión con `max_depth = 10` y `min_samples_leaf = 5`.
  - KNN con escalado estándar y `k = 20`.
  - Los hiperparámetros se eligen con búsqueda en rejilla y validación cruzada de tres particiones, usando solo el conjunto de entrenamiento.
- **Referencia:** un baseline que predice siempre la media de las evaluaciones de entrenamiento.

## Resultados (conjunto de test)

| Modelo            | MAE (cp) | RMSE (cp) | R²    |
| ----------------- | -------- | --------- | ----- |
| Baseline (media)  | 115,1    | 239,7     | 0,000 |
| Árbol de decisión | 96,6     | 200,3     | 0,301 |
| KNN               | 92,4     | 188,3     | 0,383 |

Ambos modelos superan al baseline. KNN obtiene el menor error, aunque la diferencia con el árbol es pequeña y se obtuvo con una única división de los datos. Los tiempos de entrenamiento y predicción dependen del equipo; en las pruebas, el árbol predice en prácticamente cero segundos y KNN tarda del orden de decenas de segundos en predecir el test completo.

Un MAE de 92,4 cp equivale a unos 0,92 peones de error medio frente a Stockfish en posiciones del test.

## Limitaciones

- Las características son estáticas: no se detectan tácticas, combinaciones ni mates. Las piezas colgadas se aproximan con una regla simple que no tiene en cuenta si la amenaza se puede resolver.
- Las posiciones con mate se excluyen del entrenamiento, así que las métricas no describen esos casos. La aplicación puede recibirlos y devolver un número igualmente.
- Las evaluaciones se recortan a ±10 peones, y las métricas se calculan contra el valor recortado.
- La muestra procede de las primeras posiciones del archivo de Lichess, no de una selección aleatoria de todo el conjunto.
- Stockfish es la referencia adoptada, no una verdad absoluta. En la aplicación se usa a profundidad fija (15) y las evaluaciones del dataset tienen profundidades variables.
- La diferencia entre árbol y KNN no tiene un intervalo de confianza calculado.

## Posibles mejoras

- Analizar si una pieza amenazada puede escapar, ser defendida o intercambiarse.
- Añadir características de clavadas, peones pasados y debilidades estructurales.
- Usar una muestra aleatoria de todo el conjunto de datos.
- Probar modelos más potentes, como Random Forest o gradient boosting, en el mismo conjunto de test.
- Calcular intervalos de confianza mediante bootstrap para la comparación entre algoritmos.

## Licencia y créditos

Las evaluaciones proceden de la base de datos pública de [Lichess](https://database.lichess.org/). Stockfish es un proyecto de código abierto con su propia licencia.
