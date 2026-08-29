from typing import List, Optional, Dict, Any
from models.mascota import Mascota
from models.vacuna import Vacuna
from models.visita import VisitaVeterinaria
from repositories.db import get_connection


class MascotaRepository:
    def crear(self, mascota: Mascota) -> Mascota:
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            INSERT INTO mascotas (nombre, especie, raza, fecha_nacimiento, activo)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(
            query,
            (
                mascota.nombre.strip(),
                mascota.especie.strip(),
                mascota.raza.strip() if mascota.raza else None,
                mascota.fecha_nacimiento,
                1 if mascota.activo else 0,
            ),
        )
        conn.commit()
        mascota.id = cursor.lastrowid
        cursor.close()
        conn.close()
        return mascota

    def obtener_por_id(self, id_: int) -> Optional[Mascota]:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM mascotas WHERE id = %s", (id_,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return Mascota.from_row(row) if row else None

    def obtener_todas(self, solo_activas: bool = False, especie: Optional[str] = None) -> List[Mascota]:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM mascotas WHERE 1=1"
        params = []

        if solo_activas:
            query += " AND activo = 1"
        if especie:
            query += " AND LOWER(especie) = LOWER(%s)"
            params.append(especie.strip())

        query += " ORDER BY id ASC"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [Mascota.from_row(r) for r in rows]

    def actualizar(self, mascota: Mascota) -> bool:
        if not mascota.id:
            return False
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            UPDATE mascotas
            SET nombre = %s, especie = %s, raza = %s, fecha_nacimiento = %s, activo = %s
            WHERE id = %s
        """
        cursor.execute(
            query,
            (
                mascota.nombre.strip(),
                mascota.especie.strip(),
                mascota.raza.strip() if mascota.raza else None,
                mascota.fecha_nacimiento,
                1 if mascota.activo else 0,
                mascota.id,
            ),
        )
        conn.commit()
        afectadas = cursor.rowcount
        cursor.close()
        conn.close()
        return afectadas > 0

    def eliminar_logico(self, id_: int) -> bool:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE mascotas SET activo = 0 WHERE id = %s", (id_,))
        conn.commit()
        afectadas = cursor.rowcount
        cursor.close()
        conn.close()
        return afectadas > 0

    def eliminar_fisico(self, id_: int) -> bool:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM mascotas WHERE id = %s", (id_,))
        conn.commit()
        afectadas = cursor.rowcount
        cursor.close()
        conn.close()
        return afectadas > 0

    def obtener_resumen_estadistico(self) -> List[Dict[str, Any]]:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT 
                m.especie AS especie,
                COUNT(DISTINCT m.id) AS total_mascotas,
                COUNT(DISTINCT v.id) AS total_vacunas,
                COUNT(DISTINCT vis.id) AS total_visitas,
                COALESCE(SUM(vis.costo), 0.0) AS gasto_total,
                COALESCE(AVG(vis.costo), 0.0) AS promedio_visita
            FROM mascotas m
            LEFT JOIN vacunas v ON m.id = v.mascota_id
            LEFT JOIN visitas_veterinarias vis ON m.id = vis.mascota_id
            GROUP BY m.especie
            ORDER BY total_mascotas DESC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [
            {
                "especie": r["especie"],
                "total_mascotas": r["total_mascotas"],
                "total_vacunas": r["total_vacunas"],
                "total_visitas": r["total_visitas"],
                "gasto_total": round(float(r["gasto_total"]), 2),
                "promedio_visita": round(float(r["promedio_visita"]), 2),
            }
            for r in rows
        ]

    def obtener_historial_completo(self, mascota_id: int) -> Optional[Dict[str, Any]]:
        mascota = self.obtener_por_id(mascota_id)
        if not mascota:
            return None

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM vacunas WHERE mascota_id = %s ORDER BY fecha_aplicada DESC", (mascota_id,))
        vacunas = [Vacuna.from_row(r) for r in cursor.fetchall()]

        cursor.execute("SELECT * FROM visitas_veterinarias WHERE mascota_id = %s ORDER BY fecha DESC", (mascota_id,))
        visitas = [VisitaVeterinaria.from_row(r) for r in cursor.fetchall()]

        cursor.close()
        conn.close()

        return {
            "mascota": mascota,
            "vacunas": vacunas,
            "visitas": visitas,
            "total_gasto": sum(v.costo for v in visitas),
        }
