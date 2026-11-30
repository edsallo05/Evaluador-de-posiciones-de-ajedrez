import chess
import chess.engine
import chess.svg
import joblib
import streamlit as st
import streamlit.components.v1 as components

from src.features import extraer_caracteristicas
from src.train import COLUMNAS_X
from src.utils import a_peones, formatear, interpretar

RUTA_STOCKFISH = "stockfish.exe"
PROFUNDIDAD = 15  # profundidad de búsqueda de Stockfish en la app

GUIA = """
**Letras de las piezas** (en mayúscula; el peón no tiene letra):

| Pieza | Letra | Ejemplo |
|---|---|---|
| Rey | K | Kf1 |
| Dama | Q | Qd4 |
| Torre | R | Rd1 |
| Alfil | B | Bc4 |
| Caballo | N | Nf3 |
| Peón | (ninguna) | e4 |

**Otros símbolos:**
- **x**: captura. `Nxe5` (el caballo captura en e5), `exd5` (el peón de la columna e captura en d5).
- **O-O**: enroque corto. **O-O-O**: enroque largo.
- **=Q**: promoción. `e8=Q` corona el peón en dama.
- **+**: jaque. **#**: mate.
- **Desambiguación**: si dos piezas iguales pueden ir a la misma casilla, indica de cuál se trata. `Nbd2` mueve el caballo de la columna b.

**Formato alternativo:** también se acepta origen y destino, por ejemplo `e2e4`.

**Nota:** se usan letras inglesas (N de *knight* para el caballo, R de *rook* para la torre), que es el estándar de los programas de ajedrez.
"""


@st.cache_resource
def cargar_modelos():
    return joblib.load("models/arbol.joblib"), joblib.load("models/knn.joblib")


@st.cache_resource
def cargar_motor():
    """Arranca Stockfish una sola vez. Devuelve None si no encuentra el ejecutable."""
    try:
        return chess.engine.SimpleEngine.popen_uci(RUTA_STOCKFISH)
    except (FileNotFoundError, chess.engine.EngineError, OSError):
        return None


def evaluar_stockfish(motor, tablero):
    """Evaluación de Stockfish en peones, desde las blancas. None si no se puede calcular."""
    if motor is None or tablero.is_game_over():
        return None
    try:
        info = motor.analyse(tablero, chess.engine.Limit(depth=PROFUNDIDAD))
    except chess.engine.EngineTerminatedError:
        return None
    puntuacion = info["score"].white()
    if puntuacion.is_mate():
        return None
    return puntuacion.score() / 100


def parsear_jugada(tablero, texto):
    """Acepta notación SAN (e4, Nf3) o UCI (e2e4). Devuelve None si no es legal."""
    texto = texto.strip()
    if not texto:
        return None
    try:
        return tablero.parse_san(texto)
    except ValueError:
        pass
    try:
        mov = chess.Move.from_uci(texto)
    except ValueError:
        return None
    return mov if mov in tablero.legal_moves else None


def predecir(modelo, tablero):
    caract = extraer_caracteristicas(tablero.fen())
    caract["turno_blancas"] = int(tablero.turn == chess.WHITE)
    X = [[caract[c] for c in COLUMNAS_X]]
    return a_peones(modelo.predict(X)[0])


# ---- Callbacks ----

def jugar():
    mov = parsear_jugada(st.session_state.tablero, st.session_state.entrada_jugada)
    st.session_state.error_jugada = mov is None
    if mov is not None:
        st.session_state.tablero.push(mov)
    st.session_state.entrada_jugada = ""


def deshacer():
    if st.session_state.tablero.move_stack:
        st.session_state.tablero.pop()


def reiniciar():
    st.session_state.tablero = chess.Board()
    st.session_state.error_jugada = False


def cargar_fen():
    try:
        st.session_state.tablero = chess.Board(st.session_state.entrada_fen)
        st.session_state.error_fen = False
    except ValueError:
        st.session_state.error_fen = True
    st.session_state.entrada_fen = ""


# ---- Estado inicial ----

arbol, knn = cargar_modelos()
motor = cargar_motor()

if "tablero" not in st.session_state:
    st.session_state.tablero = chess.Board()
    st.session_state.error_jugada = False
    st.session_state.error_fen = False

tablero = st.session_state.tablero

# ---- Interfaz ----

st.title("Evaluador de posiciones de ajedrez")

col_tablero, col_control = st.columns([3, 2])

with col_tablero:
    girar = st.checkbox("Girar tablero")
    ultima = tablero.peek() if tablero.move_stack else None
    svg = chess.svg.board(
        board=tablero,
        size=420,
        lastmove=ultima,
        orientation=chess.BLACK if girar else chess.WHITE,
    )
    components.html(svg, height=440)

with col_control:
    st.text_input(
        "Jugada (ej. e4, Nf3, e2e4)",
        key="entrada_jugada",
        on_change=jugar,
    )
    if st.session_state.error_jugada:
        st.error("Jugada no válida en esta posición.")

    b1, b2 = st.columns(2)
    b1.button("Deshacer", on_click=deshacer, use_container_width=True)
    b2.button("Reiniciar", on_click=reiniciar, use_container_width=True)

    with st.expander("Guía para escribir jugadas"):
        st.markdown(GUIA)

    with st.expander("Cargar posición desde FEN"):
        st.text_input("FEN", key="entrada_fen", placeholder="Pega aquí un FEN")
        st.button("Cargar FEN", on_click=cargar_fen)
        if st.session_state.error_fen:
            st.error("El FEN no es válido.")

    with st.expander("Ver jugadas legales"):
        st.write(", ".join(tablero.san(m) for m in tablero.legal_moves))

    st.divider()

    if tablero.is_game_over():
        st.warning(
            "La partida ha terminado. Los modelos no detectan mates ni tablas, "
            "así que su valor no es fiable en esta posición."
        )

    sf = evaluar_stockfish(motor, tablero)

    if motor is None:
        st.info("No se encuentra stockfish.exe en la carpeta del proyecto. Solo se muestran los modelos.")

    col_arbol, col_knn, col_sf = st.columns(3)

    for col, nombre, modelo in [(col_arbol, "Árbol de decisión", arbol), (col_knn, "KNN", knn)]:
        valor = predecir(modelo, tablero)
        col.metric(nombre, formatear(valor))
        col.caption(interpretar(valor))

    if sf is not None:
        col_sf.metric("Stockfish", formatear(sf))
        col_sf.caption(interpretar(sf))
    else:
        col_sf.metric("Stockfish", "—")
        col_sf.caption("No disponible en esta posición")