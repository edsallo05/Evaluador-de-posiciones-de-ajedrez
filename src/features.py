import chess

VALORES = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3,
           chess.ROOK: 5, chess.QUEEN: 9}

# Al atacar, el rey cuenta como una pieza muy valiosa (no puede capturar sin riesgo)
VALORES_ATACANTE = {**VALORES, chess.KING: 100}

CENTRO = [chess.D4, chess.D5, chess.E4, chess.E5]


def balance_material(board: chess.Board) -> int:
    """Positivo si ventaja blanca, negativo si ventaja negra."""
    balance = 0
    for tipo, valor in VALORES.items():
        balance += len(board.pieces(tipo, chess.WHITE)) * valor
        balance -= len(board.pieces(tipo, chess.BLACK)) * valor
    return balance


def movilidad(board: chess.Board) -> tuple[int, int]:
    """Número de jugadas legales para cada bando."""
    tablero = board.copy()
    tablero.turn = chess.WHITE
    mov_blancas = tablero.legal_moves.count()
    tablero.turn = chess.BLACK
    mov_negras = tablero.legal_moves.count()
    return mov_blancas, mov_negras


def control_centro(board: chess.Board) -> tuple[int, int]:
    """Número de ataques de cada bando sobre las casillas centrales."""
    blancas = sum(len(board.attackers(chess.WHITE, c)) for c in CENTRO)
    negras = sum(len(board.attackers(chess.BLACK, c)) for c in CENTRO)
    return blancas, negras


def actividad(board: chess.Board) -> tuple[int, int]:
    """Casillas atacadas por caballos, alfiles y torres de cada bando."""
    def total(color):
        n = 0
        for tipo in (chess.KNIGHT, chess.BISHOP, chess.ROOK):
            for casilla in board.pieces(tipo, color):
                n += len(board.attacks(casilla))
        return n
    return total(chess.WHITE), total(chess.BLACK)


def seguridad_rey(board: chess.Board) -> tuple[int, int]:
    """Casillas adyacentes al rey de cada bando que atacan las piezas rivales."""
    def expuestas(color):
        rey = board.king(color)
        if rey is None:
            return 0
        rival = not color
        return sum(board.is_attacked_by(rival, c) for c in board.attacks(rey))
    return expuestas(chess.WHITE), expuestas(chess.BLACK)


def piezas_colgadas(board: chess.Board, color: chess.Color) -> int:
    """Valor de las piezas de `color` que el rival ataca y que no están
    bien defendidas. Cuenta como colgada si no tiene defensores, o si la
    ataca una pieza de menor valor. No tiene en cuenta clavadas ni rayos X."""
    rival = not color
    total = 0
    for casilla, pieza in board.piece_map().items():
        if pieza.color != color or pieza.piece_type == chess.KING:
            continue
        atacantes = board.attackers(rival, casilla)
        if not atacantes:
            continue
        defensores = board.attackers(color, casilla)
        menor_atacante = min(VALORES_ATACANTE[board.piece_at(a).piece_type]
                             for a in atacantes)
        valor = VALORES[pieza.piece_type]
        if not defensores or menor_atacante < valor:
            total += valor
    return total


def extraer_caracteristicas(fen: str) -> dict:
    """Convierte un FEN en un diccionario con todas las características."""
    board = chess.Board(fen)
    mov_b, mov_n = movilidad(board)
    cen_b, cen_n = control_centro(board)
    act_b, act_n = actividad(board)
    rey_b, rey_n = seguridad_rey(board)
    return {
        "material": balance_material(board),
        "movilidad_blancas": mov_b,
        "movilidad_negras": mov_n,
        "centro_blancas": cen_b,
        "centro_negras": cen_n,
        "actividad_blancas": act_b,
        "actividad_negras": act_n,
        "rey_expuesto_blancas": rey_b,
        "rey_expuesto_negras": rey_n,
        "piezas_colgadas_blancas": piezas_colgadas(board, chess.WHITE),
        "piezas_colgadas_negras": piezas_colgadas(board, chess.BLACK),
    }


if __name__ == "__main__":
    # Posición inicial: material 0, movilidad 20 para cada bando, sin piezas colgadas
    print(extraer_caracteristicas(chess.STARTING_FEN))
    # 1.e4 a6 2.Bb5: el alfil blanco de b5 está colgado (lo ataca el peón de a6)
    prueba = chess.Board("rnbqkbnr/1ppppppp/p7/1B6/4P3/8/PPPP1PPP/RNBQK1NR b KQkq - 1 2")
    print("Colgadas blancas (esperado 3):", piezas_colgadas(prueba, chess.WHITE))
    print("Colgadas negras (esperado 0):", piezas_colgadas(prueba, chess.BLACK))