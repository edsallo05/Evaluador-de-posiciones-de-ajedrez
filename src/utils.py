def a_peones(cp: float) -> float:
    """Convierte centipeones en peones (100 cp = 1 peón)."""
    return cp / 100


def formatear(peones: float) -> str:
    """Devuelve el valor con signo y dos decimales: +1.24, -0.35, +0.00."""
    signo = "+" if peones > 0 else ""
    return f"{signo}{peones:.2f}"


def interpretar(peones: float) -> str:
    """Frase orientativa que acompaña al número."""
    valor = abs(peones)
    if valor < 0.3:
        frase = "posición equilibrada"
    elif valor < 1.0:
        frase = "ligera ventaja"
    elif valor < 2.5:
        frase = "ventaja clara"
    else:
        frase = "ventaja decisiva"

    if valor < 0.3:
        return frase
    bando = "blancas" if peones > 0 else "negras"
    return f"{frase} para las {bando}"