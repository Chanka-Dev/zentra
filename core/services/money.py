from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from core.exceptions import ReglaNegocioError

CENTAVO = Decimal("0.01")
CERO = Decimal("0.00")


def dinero(valor, campo="monto"):
    if isinstance(valor, bool):
        raise ReglaNegocioError(f"{campo} debe ser un importe decimal válido.")

    try:
        importe = valor if isinstance(valor, Decimal) else Decimal(str(valor))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ReglaNegocioError(f"{campo} debe ser un importe decimal válido.") from exc

    if not importe.is_finite():
        raise ReglaNegocioError(f"{campo} debe ser un importe decimal finito.")

    return importe.quantize(CENTAVO, rounding=ROUND_HALF_UP)


def cantidad_entera(valor, campo="cantidad"):
    if isinstance(valor, bool):
        raise ReglaNegocioError(f"{campo} debe ser un número entero.")

    try:
        cantidad = Decimal(str(valor))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ReglaNegocioError(f"{campo} debe ser un número entero.") from exc

    if not cantidad.is_finite() or cantidad != cantidad.to_integral_value():
        raise ReglaNegocioError(f"{campo} debe ser un número entero.")

    return int(cantidad)
