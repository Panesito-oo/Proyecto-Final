from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional, Dict, Any


@dataclass
class Mascota:
    id              : int
    nombre          : str
    especie         : str
    raza            : str
    fecha_nacimiento: str
    activo          : bool = True
    fecha_creacion  : str = None

    def calcular_edad(self) -> str:
        try:
            if isinstance(self.fecha_nacimiento, (datetime, date)):
                fn = self.fecha_nacimiento if isinstance(self.fecha_nacimiento, date) else self.fecha_nacimiento.date()
            else:
                fn = datetime.strptime(str(self.fecha_nacimiento), "%Y-%m-%d").date()
            
            hoy = date.today()
            if fn > hoy:
                return "Fecha inválida"

            anos = hoy.year - fn.year
            meses = hoy.month - fn.month
            if hoy.day < fn.day:
                meses -= 1
            if meses < 0:
                anos -= 1
                meses += 12

            if anos == 0 and meses == 0:
                return f"{(hoy - fn).days} días"
            elif anos == 0:
                return f"{meses} meses"
            elif meses == 0:
                return f"{anos} años"
            return f"{anos} años, {meses} meses"
        except Exception:
            return "N/D"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "nombre": self.nombre,
            "especie": self.especie,
            "raza": self.raza or "Mestizo",
            "fecha_nacimiento": str(self.fecha_nacimiento),
            "edad": self.calcular_edad(),
            "activo": bool(self.activo),
            "fecha_creacion": str(self.fecha_creacion) if self.fecha_creacion else None,
        }

    @classmethod
    def from_row(cls, row: dict) -> "Mascota":
        return cls(
            id=row["id"],
            nombre=row["nombre"],
            especie=row["especie"],
            raza=row.get("raza"),
            fecha_nacimiento=str(row["fecha_nacimiento"]),
            activo=bool(row["activo"]),
            fecha_creacion=str(row["fecha_creacion"]) if row.get("fecha_creacion") else None,
        )
