from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional, Dict, Any


@dataclass
class Vacuna:
    id                   : int
    mascota_id           : int
    tipo                 : str
    fecha_aplicada       : str
    intervalo_minimo_dias: int
    proxima_dosis        : str = None
    nombre_mascota       : str = None

    def dias_hasta_proxima(self) -> Optional[int]:
        if not self.proxima_dosis:
            return None
        try:
            if isinstance(self.proxima_dosis, (datetime, date)):
                fp = self.proxima_dosis if isinstance(self.proxima_dosis, date) else self.proxima_dosis.date()
            else:
                fp = datetime.strptime(str(self.proxima_dosis), "%Y-%m-%d").date()
            return (fp - date.today()).days
        except Exception:
            return None

    def estado_vigencia(self) -> str:
        dias = self.dias_hasta_proxima()
        if dias is None:
            return "N/D"
        if dias < 0:
            return f"Vencida hace {abs(dias)} días"
        elif dias <= 15:
            return f"Por vencer en {dias} días"
        return f"Vigente ({dias} días)"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "mascota_id": self.mascota_id,
            "nombre_mascota": self.nombre_mascota,
            "tipo": self.tipo,
            "fecha_aplicada": str(self.fecha_aplicada),
            "intervalo_minimo_dias": self.intervalo_minimo_dias,
            "proxima_dosis": str(self.proxima_dosis) if self.proxima_dosis else None,
            "estado": self.estado_vigencia(),
        }

    @classmethod
    def from_row(cls, row: dict) -> "Vacuna":
        return cls(
            id=row["id"],
            mascota_id=row["mascota_id"],
            tipo=row["tipo"],
            fecha_aplicada=str(row["fecha_aplicada"]),
            intervalo_minimo_dias=row["intervalo_minimo_dias"],
            proxima_dosis=str(row["proxima_dosis"]) if row.get("proxima_dosis") else None,
            nombre_mascota=row.get("nombre_mascota"),
        )
