from typing import List, Optional
from models.visita import VisitaVeterinaria
from repositories.visita_repository import VisitaRepository
from repositories.mascota_repository import MascotaRepository
from services.auditoria_service import AuditoriaService
from exceptions.errores_dominio import MascotaNoEncontradaError, MascotaInactivaError, DatoInvalidoError
from utils.validadores import validar_fecha, validar_texto, validar_monto_positivo


class VisitaService:
    def __init__(
        self,
        visita_repo: VisitaRepository = None,
        mascota_repo: MascotaRepository = None,
        auditoria_service: AuditoriaService = None,
    ):
        self.repo = visita_repo or VisitaRepository()
        self.mascota_repo = mascota_repo or MascotaRepository()
        self.auditoria = auditoria_service or AuditoriaService()

    def registrar_visita(
        self,
        mascota_id: int,
        fecha: str,
        motivo: str,
        diagnostico: Optional[str] = None,
        costo: float = 0.0,
    ) -> VisitaVeterinaria:
        mascota = self.mascota_repo.obtener_por_id(mascota_id)
        if not mascota:
            raise MascotaNoEncontradaError(mascota_id)
        if not mascota.activo:
            raise MascotaInactivaError(mascota_id, mascota.nombre)

        fecha_val = validar_fecha(fecha, "Fecha de la visita", permitir_futura=False)
        motivo_val = validar_texto(motivo, "Motivo de la visita", min_len=3)
        costo_val = validar_monto_positivo(costo, "Costo de la consulta")

        nueva_visita = VisitaVeterinaria(
            id=None,
            mascota_id=mascota_id,
            fecha=fecha_val,
            motivo=motivo_val,
            diagnostico=diagnostico.strip() if diagnostico and diagnostico.strip() else None,
            costo=costo_val,
            nombre_mascota=mascota.nombre,
        )

        creada = self.repo.crear(nueva_visita)
        self.auditoria.registrar_evento(
            entidad="VISITA",
            operacion="CREAR",
            detalles={"id": creada.id, "mascota_id": mascota_id, "costo": creada.costo, "motivo": creada.motivo},
        )
        return creada

    def listar_por_mascota(self, mascota_id: int) -> List[VisitaVeterinaria]:
        self.mascota_repo.obtener_por_id(mascota_id)
        return self.repo.obtener_por_mascota(mascota_id)

    def listar_todas(self) -> List[VisitaVeterinaria]:
        return self.repo.obtener_todas()

    def obtener_total_gastado_mascota(self, mascota_id: int) -> float:
        self.mascota_repo.obtener_por_id(mascota_id)
        return self.repo.obtener_total_gastado(mascota_id)

    def eliminar_visita(self, visita_id: int) -> bool:
        visita = self.repo.obtener_por_id(visita_id)
        if not visita:
            raise DatoInvalidoError(f"No existe consulta con ID {visita_id}.")

        exito = self.repo.eliminar(visita_id)
        self.auditoria.registrar_evento(
            entidad="VISITA",
            operacion="ELIMINAR",
            detalles={"id": visita_id, "mascota_id": visita.mascota_id},
        )
        return exito
