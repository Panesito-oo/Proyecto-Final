from typing import List, Optional
from models.vacuna import Vacuna
from repositories.db import get_connection


class VacunaRepository:
    def crear(self, vacuna: Vacuna) -> Vacuna:
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            INSERT INTO vacunas (mascota_id, tipo, fecha_aplicada, intervalo_minimo_dias, proxima_dosis)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(
            query,
            (
                vacuna.mascota_id,
                vacuna.tipo.strip(),
                vacuna.fecha_aplicada,
                vacuna.intervalo_minimo_dias,
                vacuna.proxima_dosis,
            ),
        )
        conn.commit()
        vacuna.id = cursor.lastrowid
        cursor.close()
        conn.close()
        return vacuna

    def obtener_por_id(self, id_: int) -> Optional[Vacuna]:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT v.*, m.nombre AS nombre_mascota
            FROM vacunas v
            JOIN mascotas m ON v.mascota_id = m.id
            WHERE v.id = %s
        """
        cursor.execute(query, (id_,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return Vacuna.from_row(row) if row else None

    def obtener_por_mascota(self, mascota_id: int) -> List[Vacuna]:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT v.*, m.nombre AS nombre_mascota
            FROM vacunas v
            JOIN mascotas m ON v.mascota_id = m.id
            WHERE v.mascota_id = %s
            ORDER BY v.fecha_aplicada DESC
        """
        cursor.execute(query, (mascota_id,))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [Vacuna.from_row(r) for r in rows]

    def obtener_todas(self) -> List[Vacuna]:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT v.*, m.nombre AS nombre_mascota
            FROM vacunas v
            JOIN mascotas m ON v.mascota_id = m.id
            ORDER BY v.fecha_aplicada DESC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [Vacuna.from_row(r) for r in rows]

    def obtener_ultima_por_tipo(self, mascota_id: int, tipo: str) -> Optional[Vacuna]:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT * FROM vacunas
            WHERE mascota_id = %s AND LOWER(tipo) = LOWER(%s)
            ORDER BY fecha_aplicada DESC, id DESC
            LIMIT 1
        """
        cursor.execute(query, (mascota_id, tipo.strip()))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return Vacuna.from_row(row) if row else None

    def eliminar(self, id_: int) -> bool:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM vacunas WHERE id = %s", (id_,))
        conn.commit()
        afectadas = cursor.rowcount
        cursor.close()
        conn.close()
        return afectadas > 0

    def obtener_alertas_vacunacion(self) -> List[Vacuna]:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT v.*, m.nombre AS nombre_mascota
            FROM vacunas v
            JOIN mascotas m ON v.mascota_id = m.id
            WHERE m.activo = 1 
              AND v.proxima_dosis IS NOT NULL
              AND v.proxima_dosis <= DATE_ADD(CURDATE(), INTERVAL 30 DAY)
            ORDER BY v.proxima_dosis ASC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [Vacuna.from_row(r) for r in rows]
