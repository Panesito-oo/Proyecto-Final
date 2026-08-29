from typing import List, Optional
from models.visita import VisitaVeterinaria
from repositories.db import get_connection


class VisitaRepository:
    def crear(self, visita: VisitaVeterinaria) -> VisitaVeterinaria:
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            INSERT INTO visitas_veterinarias (mascota_id, fecha, motivo, diagnostico, costo)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(
            query,
            (
                visita.mascota_id,
                visita.fecha,
                visita.motivo.strip(),
                visita.diagnostico.strip() if visita.diagnostico else None,
                visita.costo,
            ),
        )
        conn.commit()
        visita.id = cursor.lastrowid
        cursor.close()
        conn.close()
        return visita

    def obtener_por_id(self, id_: int) -> Optional[VisitaVeterinaria]:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT vis.*, m.nombre AS nombre_mascota
            FROM visitas_veterinarias vis
            JOIN mascotas m ON vis.mascota_id = m.id
            WHERE vis.id = %s
        """
        cursor.execute(query, (id_,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return VisitaVeterinaria.from_row(row) if row else None

    def obtener_por_mascota(self, mascota_id: int) -> List[VisitaVeterinaria]:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT vis.*, m.nombre AS nombre_mascota
            FROM visitas_veterinarias vis
            JOIN mascotas m ON vis.mascota_id = m.id
            WHERE vis.mascota_id = %s
            ORDER BY vis.fecha DESC
        """
        cursor.execute(query, (mascota_id,))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [VisitaVeterinaria.from_row(r) for r in rows]

    def obtener_todas(self) -> List[VisitaVeterinaria]:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT vis.*, m.nombre AS nombre_mascota
            FROM visitas_veterinarias vis
            JOIN mascotas m ON vis.mascota_id = m.id
            ORDER BY vis.fecha DESC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [VisitaVeterinaria.from_row(r) for r in rows]

    def obtener_total_gastado(self, mascota_id: int) -> float:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT COALESCE(SUM(costo), 0.0) AS total FROM visitas_veterinarias WHERE mascota_id = %s",
            (mascota_id,),
        )
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return float(row["total"]) if row and row.get("total") is not None else 0.0

    def eliminar(self, id_: int) -> bool:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM visitas_veterinarias WHERE id = %s", (id_,))
        conn.commit()
        afectadas = cursor.rowcount
        cursor.close()
        conn.close()
        return afectadas > 0
