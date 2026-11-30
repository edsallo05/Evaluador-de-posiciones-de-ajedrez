import pandas as pd

df = pd.read_csv("data/dataset.csv")
df["turno"] = df["fen"].str.split().str[1]  # 'w' o 'b'

for turno, grupo in df.groupby("turno"):
    corr = grupo["material"].corr(grupo["cp"])
    print(f"Turno {turno}: correlación material-cp = {corr:.3f}, filas = {len(grupo)}")