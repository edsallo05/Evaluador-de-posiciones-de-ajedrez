import os
import time
import joblib

import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

SEMILLA = 42

COLUMNAS_X = [
    "material", "movilidad_blancas", "movilidad_negras",
    "centro_blancas", "centro_negras",
    "actividad_blancas", "actividad_negras",
    "rey_expuesto_blancas", "rey_expuesto_negras",
    "turno_blancas",
    "piezas_colgadas_blancas", "piezas_colgadas_negras",
]


def cargar_datos():
    df = pd.read_csv("data/dataset.csv")
    df["turno_blancas"] = (df["fen"].str.split().str[1] == "w").astype(int)
    return df[COLUMNAS_X], df["cp"]


def medir(nombre, modelo, X_train, y_train, X_test, y_test):
    t0 = time.perf_counter()
    modelo.fit(X_train, y_train)
    t_entreno = time.perf_counter() - t0

    t0 = time.perf_counter()
    pred = modelo.predict(X_test)
    t_pred = time.perf_counter() - t0

    return {
        "modelo": nombre,
        "MAE": mean_absolute_error(y_test, pred),
        "RMSE": np.sqrt(mean_squared_error(y_test, pred)),
        "R2": r2_score(y_test, pred),
        "t_entreno_s": round(t_entreno, 2),
        "t_prediccion_s": round(t_pred, 2),
    }


def main():
    X, y = cargar_datos()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEMILLA
    )
    print(f"Entrenamiento: {len(X_train)} | Test: {len(X_test)}")

    resultados = []

    # 1. Baseline: predice siempre la media del entrenamiento
    baseline = DummyRegressor(strategy="mean")
    resultados.append(medir("Baseline (media)", baseline,
                            X_train, y_train, X_test, y_test))

    # 2. Árbol de decisión con búsqueda de hiperparámetros
    arbol = GridSearchCV(
        DecisionTreeRegressor(random_state=SEMILLA),
        param_grid={
            "max_depth": [5, 10, 15, 20, None],
            "min_samples_leaf": [5, 20, 50, 100],
        },
        cv=3,
        scoring="neg_mean_absolute_error",
        n_jobs=-1,
    )
    resultados.append(medir("Árbol de decisión", arbol,
                            X_train, y_train, X_test, y_test))
    print("Mejores parámetros del árbol:", arbol.best_params_)

    # 3. KNN con escalado dentro de un Pipeline
    knn = GridSearchCV(
        Pipeline([
            ("escalado", StandardScaler()),
            ("knn", KNeighborsRegressor(n_jobs=-1)),
        ]),
        param_grid={"knn__n_neighbors": [5, 10, 20, 50]},
        cv=3,
        scoring="neg_mean_absolute_error",
        n_jobs=1,
    )
    resultados.append(medir("KNN", knn,
                            X_train, y_train, X_test, y_test))
    print("Mejores parámetros de KNN:", knn.best_params_)

    # Tabla final
    tabla = pd.DataFrame(resultados).set_index("modelo")
    print("\n", tabla.round(3))

    os.makedirs("results", exist_ok=True)
    tabla.to_csv("results/resultados.csv")
    print("\nResultados guardados en results/resultados.csv")

    os.makedirs("models", exist_ok=True)
    joblib.dump(arbol.best_estimator_, "models/arbol.joblib")
    joblib.dump(knn.best_estimator_, "models/knn.joblib")

if __name__ == "__main__":
    main()