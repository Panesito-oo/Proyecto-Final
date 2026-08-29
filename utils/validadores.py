from datetime import datetime, date
from typing import Any
from exceptions.errores_dominio import FechaInvalidaError, DatoInvalidoError


def validar_fecha(fecha_str: str, campo: str = "Fecha", permitir_futura: bool = False) -> str:
    if not fecha_str or not isinstance(fecha_str, str):
        raise FechaInvalidaError(f"El campo '{campo}' no puede estar vacío.")

    fecha_limpia = fecha_str.strip()
    try:
        f_dt = datetime.strptime(fecha_limpia, "%Y-%m-%d").date()
    except ValueError:
        raise FechaInvalidaError(f"El formato de '{campo}' debe ser AAAA-MM-DD (ej. 2023-05-15).")

    if not permitir_futura and f_dt > date.today():
        raise FechaInvalidaError(f"El campo '{campo}' no puede ser una fecha futura.")

    return fecha_limpia


def validar_texto(texto: str, campo: str, min_len: int = 1) -> str:
    if not texto or not isinstance(texto, str) or len(texto.strip()) < min_len:
        raise DatoInvalidoError(f"El campo '{campo}' es obligatorio (mínimo {min_len} caracteres).")
    return texto.strip()


def validar_monto_positivo(monto: Any, campo: str = "Costo") -> float:
    try:
        m = float(monto)
    except (ValueError, TypeError):
        raise DatoInvalidoError(f"El campo '{campo}' debe ser un número válido.")

    if m < 0:
        raise DatoInvalidoError(f"El campo '{campo}' no puede ser negativo.")
    return m


def validar_entero_positivo(valor: Any, campo: str, min_val: int = 1) -> int:
    try:
        v = int(valor)
    except (ValueError, TypeError):
        raise DatoInvalidoError(f"El campo '{campo}' debe ser un número entero.")

    if v < min_val:
        raise DatoInvalidoError(f"El campo '{campo}' debe ser mayor o igual a {min_val}.")
    return v
