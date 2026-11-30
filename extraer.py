import io
import json
import zstandard as zstd

def extraer_muestra(ruta_zst, ruta_salida, n=200_000):
    dctx = zstd.ZstdDecompressor()
    escritas = 0
    with open(ruta_zst, "rb") as fh, open(ruta_salida, "w", encoding="utf-8") as out:
        try:
            with dctx.stream_reader(fh, read_across_frames=True) as reader:
                texto = io.TextIOWrapper(reader, encoding="utf-8")
                for linea in texto:
                    if escritas >= n:
                        break
                    try:
                        json.loads(linea)  # descarta la línea final si quedó cortada
                    except json.JSONDecodeError:
                        continue
                    out.write(linea)
                    escritas += 1
        except (zstd.ZstdError, UnicodeDecodeError):
            print("El archivo está truncado: se usan las líneas leídas hasta el corte.")
    print(f"Líneas guardadas: {escritas}")
    return escritas

if __name__ == "__main__":
    extraer_muestra("data/eval_parcial.json.zst", "data/muestra_eval.jsonl")