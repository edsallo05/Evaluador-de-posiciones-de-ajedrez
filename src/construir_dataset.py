import json
import csv
from features import extraer_caracteristicas

LIMITE_CP = 1000

def construir(ruta_entrada, ruta_salida):
    filas = []
    omitidas_mate = 0
    omitidas_error = 0

    with open(ruta_entrada, encoding="utf-8") as f:
        for linea in f:
            datos = json.loads(linea)
            mejor = max(datos["evals"], key=lambda e: e["depth"])
            pv = mejor["pvs"][0]

            if "mate" in pv:
                omitidas_mate += 1
                continue

            try:
                caract = extraer_caracteristicas(datos["fen"])
            except ValueError:
                omitidas_error += 1
                continue

            caract["fen"] = datos["fen"]
            caract["cp"] = max(-LIMITE_CP, min(LIMITE_CP, pv["cp"]))
            filas.append(caract)

    with open(ruta_salida, "w", newline="", encoding="utf-8") as out:
        escritor = csv.DictWriter(out, fieldnames=filas[0].keys())
        escritor.writeheader()
        escritor.writerows(filas)

    print(f"Posiciones guardadas: {len(filas)}")
    print(f"Omitidas por mate: {omitidas_mate}")
    print(f"Omitidas por error de lectura: {omitidas_error}")

if __name__ == "__main__":
    construir("data/muestra_eval.jsonl", "data/dataset.csv")