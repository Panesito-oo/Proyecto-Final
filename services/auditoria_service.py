import json
import os
from datetime import datetime
from typing import List, Dict, Any

DEFAULT_AUDITORIA_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "auditoria.json"
)


class AuditoriaService:
    def __init__(self, ruta_archivo: str = DEFAULT_AUDITORIA_PATH):
        self.ruta_archivo = ruta_archivo
        self._asegurar_archivo()

    def _asegurar_archivo(self) -> None:
        if not os.path.exists(self.ruta_archivo):
            with open(self.ruta_archivo, "w", encoding="utf-8") as f:
                json.dump([], f, indent=2, ensure_ascii=False)

    def registrar_evento(self, entidad: str, operacion: str, detalles: Dict[str, Any]) -> None:
        self._asegurar_archivo()
        evento = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "entidad": entidad.upper(),
            "operacion": operacion.upper(),
            "detalles": detalles,
        }

        try:
            with open(self.ruta_archivo, "r", encoding="utf-8") as f:
                eventos = json.load(f)
                if not isinstance(eventos, list):
                    eventos = []
        except (json.JSONDecodeError, FileNotFoundError):
            eventos = []

        eventos.append(evento)

        with open(self.ruta_archivo, "w", encoding="utf-8") as f:
            json.dump(eventos, f, indent=2, ensure_ascii=False)

    def leer_historial(self, limite: int = 50) -> List[Dict[str, Any]]:
        self._asegurar_archivo()
        try:
            with open(self.ruta_archivo, "r", encoding="utf-8") as f:
                eventos = json.load(f)
                return list(reversed(eventos))[:limite]
        except (json.JSONDecodeError, FileNotFoundError):
            return []
