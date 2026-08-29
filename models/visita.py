from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class VisitaVeterinaria:
    id            : int
    mascota_id    : int
    fecha         : str
    motivo        : str
    diagnostico   : str
    costo         : float
    nombre_mascota: str = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "mascota_id": self.mascota_id,
            "nombre_mascota": self.nombre_mascota,
            "fecha": str(self.fecha),
            "motivo": self.motivo,
            "diagnostico": self.diagnostico or "Sin observaciones",
            "costo": f"${self.costo:.2f}",
        }

    @classmethod
    def from_row(cls, row: dict) -> "VisitaVeterinaria":
        return cls(
            id=row["id"],
            mascota_id=row["mascota_id"],
            fecha=str(row["fecha"]),
            motivo=row["motivo"],
            diagnostico=row.get("diagnostico"),
            costo=float(row["costo"]),
            nombre_mascota=row.get("nombre_mascota"),
        )
