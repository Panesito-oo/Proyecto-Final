import os
from typing import List, Any, Optional


def limpiar_pantalla() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def imprimir_encabezado(titulo: str) -> None:
    ancho = 68
    print("\n" + "=" * ancho)
    print(titulo.center(ancho))
    print("=" * ancho + "\n")


def imprimir_exito(mensaje: str) -> None:
    print(f"\n[OK] {mensaje}")


def imprimir_alerta(mensaje: str) -> None:
    print(f"\n[AVISO] {mensaje}")


def imprimir_error(mensaje: str) -> None:
    print(f"\n[ERROR] {mensaje}")


def imprimir_info(mensaje: str) -> None:
    print(f"[INFO] {mensaje}")


def formatear_tabla(columnas: List[str], filas: List[List[Any]], titulo_tabla: Optional[str] = None) -> None:
    if not filas:
        print("\n(No hay registros para mostrar)")
        return

    filas_str = [[str(elem) if elem is not None else "-" for elem in fila] for fila in filas]
    anchos = [len(col) for col in columnas]
    for fila in filas_str:
        for i, val in enumerate(fila):
            anchos[i] = max(anchos[i], len(val))

    if titulo_tabla:
        print(f"\n--- {titulo_tabla} ---")

    # Cabecera
    linea_sep = "+-" + "-+-".join("-" * w for w in anchos) + "-+"
    print(linea_sep)
    cabecera = "| " + " | ".join(col.ljust(anchos[i]) for i, col in enumerate(columnas)) + " |"
    print(cabecera)
    print(linea_sep)

    # Filas
    for fila in filas_str:
        linea = "| " + " | ".join(val.ljust(anchos[i]) for i, val in enumerate(fila)) + " |"
        print(linea)

    print(linea_sep)
    print(f"Total: {len(filas)} registro(s)\n")


def pausar() -> None:
    input("\nPresione [ENTER] para continuar...")
