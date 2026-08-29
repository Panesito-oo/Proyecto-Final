import csv
import json
import os
from datetime import datetime
from typing import Optional
from repositories.mascota_repository import MascotaRepository
from repositories.vacuna_repository import VacunaRepository
from repositories.visita_repository import VisitaRepository
from services.auditoria_service import AuditoriaService
from exceptions.errores_dominio import ExportacionError


class ReporteService:
    def __init__(
        self,
        mascota_repo: MascotaRepository = None,
        vacuna_repo: VacunaRepository = None,
        visita_repo: VisitaRepository = None,
        auditoria_service: AuditoriaService = None,
    ):
        self.mascota_repo = mascota_repo or MascotaRepository()
        self.vacuna_repo = vacuna_repo or VacunaRepository()
        self.visita_repo = visita_repo or VisitaRepository()
        self.auditoria = auditoria_service or AuditoriaService()

    def exportar_mascotas_csv(self, ruta_archivo: Optional[str] = None) -> str:
        if not ruta_archivo:
            os.makedirs("data/reportes", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            ruta_archivo = os.path.join("data", "reportes", f"reporte_mascotas_{timestamp}.csv")

        directorio = os.path.dirname(ruta_archivo)
        if directorio and not os.path.exists(directorio):
            os.makedirs(directorio, exist_ok=True)

        try:
            mascotas = self.mascota_repo.obtener_todas(solo_activas=False)
            with open(ruta_archivo, mode="w", newline="", encoding="utf-8-sig") as f_csv:
                writer = csv.writer(f_csv)
                writer.writerow([
                    "ID",
                    "Nombre",
                    "Especie",
                    "Raza",
                    "Fecha Nacimiento",
                    "Edad Estimada",
                    "Estado",
                    "Fecha Registro",
                ])

                for m in mascotas:
                    writer.writerow([
                        m.id,
                        m.nombre,
                        m.especie,
                        m.raza or "Mestizo",
                        m.fecha_nacimiento,
                        m.calcular_edad(),
                        "Activo" if m.activo else "Inactivo",
                        m.fecha_creacion or "-",
                    ])

            self.auditoria.registrar_evento(
                entidad="EXPORTACION",
                operacion="EXPORTAR_CSV_MASCOTAS",
                detalles={"ruta": ruta_archivo, "total": len(mascotas)},
            )
            return ruta_archivo

        except Exception as e:
            raise ExportacionError(f"Error al exportar CSV de mascotas: {str(e)}")

    def exportar_vacunas_csv(self, ruta_archivo: Optional[str] = None) -> str:
        if not ruta_archivo:
            os.makedirs("data/reportes", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            ruta_archivo = os.path.join("data", "reportes", f"reporte_vacunas_{timestamp}.csv")

        directorio = os.path.dirname(ruta_archivo)
        if directorio and not os.path.exists(directorio):
            os.makedirs(directorio, exist_ok=True)

        try:
            vacunas = self.vacuna_repo.obtener_todas()
            with open(ruta_archivo, mode="w", newline="", encoding="utf-8-sig") as f_csv:
                writer = csv.writer(f_csv)
                writer.writerow([
                    "ID Vacuna",
                    "ID Mascota",
                    "Nombre Mascota",
                    "Tipo Vacuna",
                    "Fecha Aplicada",
                    "Intervalo Minimo (Dias)",
                    "Proxima Dosis",
                    "Estado Vigencia",
                ])

                for v in vacunas:
                    writer.writerow([
                        v.id,
                        v.mascota_id,
                        v.nombre_mascota or "Desconocida",
                        v.tipo,
                        v.fecha_aplicada,
                        v.intervalo_minimo_dias,
                        v.proxima_dosis or "-",
                        v.estado_vigencia(),
                    ])

            self.auditoria.registrar_evento(
                entidad="EXPORTACION",
                operacion="EXPORTAR_CSV_VACUNAS",
                detalles={"ruta": ruta_archivo, "total": len(vacunas)},
            )
            return ruta_archivo

        except Exception as e:
            raise ExportacionError(f"Error al exportar CSV de vacunas: {str(e)}")

    def generar_respaldo_json(self, ruta_archivo: Optional[str] = None) -> str:
        if not ruta_archivo:
            os.makedirs("data/reportes", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            ruta_archivo = os.path.join("data", "reportes", f"backup_{timestamp}.json")

        directorio = os.path.dirname(ruta_archivo)
        if directorio and not os.path.exists(directorio):
            os.makedirs(directorio, exist_ok=True)

        try:
            mascotas = [m.to_dict() for m in self.mascota_repo.obtener_todas()]
            vacunas = [v.to_dict() for v in self.vacuna_repo.obtener_todas()]
            visitas = [vis.to_dict() for vis in self.visita_repo.obtener_todas()]
            auditoria = self.auditoria.leer_historial(limite=100)

            respaldo = {
                "fecha_generacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "totales": {
                    "mascotas": len(mascotas),
                    "vacunas": len(vacunas),
                    "visitas": len(visitas),
                },
                "mascotas": mascotas,
                "vacunas": vacunas,
                "visitas_veterinarias": visitas,
                "auditoria_reciente": auditoria,
            }

            with open(ruta_archivo, "w", encoding="utf-8") as f:
                json.dump(respaldo, f, indent=2, ensure_ascii=False)

            self.auditoria.registrar_evento(
                entidad="RESPALDO",
                operacion="GENERAR_BACKUP_JSON",
                detalles={"ruta": ruta_archivo},
            )
            return ruta_archivo

        except Exception as e:
            raise ExportacionError(f"Error al generar respaldo JSON: {str(e)}")
