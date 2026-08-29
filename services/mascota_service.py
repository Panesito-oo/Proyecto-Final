from typing import List, Optional, Dict, Any
from models.mascota import Mascota
from repositories.mascota_repository import MascotaRepository
from services.auditoria_service import AuditoriaService
from exceptions.errores_dominio import MascotaNoEncontradaError
from utils.validadores import validar_fecha, validar_texto


class MascotaService:
    def __init__(self, mascota_repo: Optional[MascotaRepository] = None, auditoria_service: Optional[AuditoriaService] = None):
        self.repo = mascota_repo or MascotaRepository()
        self.auditoria = auditoria_service or AuditoriaService()

    def registrar_mascota(self, nombre: str, especie: str, fecha_nacimiento: str, raza: Optional[str] = None) -> Mascota:
        nombre_val = validar_texto(nombre, "Nombre de la mascota", min_len=2)
        especie_val = validar_texto(especie, "Especie de la mascota", min_len=2)
        raza_val = raza.strip() if raza and raza.strip() else None
        fecha_nac_val = validar_fecha(fecha_nacimiento, "Fecha de nacimiento", permitir_futura=False)

        nueva_mascota = Mascota(
            id=None,
            nombre=nombre_val,
            especie=especie_val.capitalize(),
            raza=raza_val.capitalize() if raza_val else None,
            fecha_nacimiento=fecha_nac_val,
            activo=True,
        )

        creada = self.repo.crear(nueva_mascota)
        self.auditoria.registrar_evento(
            entidad="MASCOTA",
            operacion="CREAR",
            detalles={"id": creada.id, "nombre": creada.nombre, "especie": creada.especie},
        )
        return creada

    def consultar_por_id(self, mascota_id: int) -> Mascota:
        mascota = self.repo.obtener_por_id(mascota_id)
        if not mascota:
            raise MascotaNoEncontradaError(mascota_id)
        return mascota

    def listar_mascotas(self, solo_activas: bool = False, especie: Optional[str] = None) -> List[Mascota]:
        return self.repo.obtener_todas(solo_activas=solo_activas, especie=especie)

    def modificar_mascota(
        self,
        mascota_id: int,
        nombre: str = None,
        especie: str = None,
        raza: str = None,
        fecha_nacimiento: str = None,
        activo: bool = None,
    ) -> Mascota:
        mascota = self.consultar_por_id(mascota_id)

        if nombre is not None:
            mascota.nombre = validar_texto(nombre, "Nombre de la mascota", min_len=2)
        if especie is not None:
            mascota.especie = validar_texto(especie, "Especie de la mascota", min_len=2).capitalize()
        if raza is not None:
            mascota.raza = raza.strip().capitalize() if raza.strip() else None
        if fecha_nacimiento is not None:
            mascota.fecha_nacimiento = validar_fecha(fecha_nacimiento, "Fecha de nacimiento", permitir_futura=False)
        if activo is not None:
            mascota.activo = bool(activo)

        self.repo.actualizar(mascota)
        self.auditoria.registrar_evento(
            entidad="MASCOTA",
            operacion="ACTUALIZAR",
            detalles=mascota.to_dict(),
        )
        return mascota

    def dar_de_baja(self, mascota_id: int) -> bool:
        mascota = self.consultar_por_id(mascota_id)
        exito = self.repo.eliminar_logico(mascota_id)
        self.auditoria.registrar_evento(
            entidad="MASCOTA",
            operacion="BAJA_LOGICA",
            detalles={"id": mascota_id, "nombre": mascota.nombre},
        )
        return exito

    def reactivar_mascota(self, mascota_id: int) -> bool:
        mascota = self.consultar_por_id(mascota_id)
        mascota.activo = True
        exito = self.repo.actualizar(mascota)
        self.auditoria.registrar_evento(
            entidad="MASCOTA",
            operacion="REACTIVAR",
            detalles={"id": mascota_id, "nombre": mascota.nombre},
        )
        return exito

    def eliminar_permanente(self, mascota_id: int) -> bool:
        mascota = self.consultar_por_id(mascota_id)
        exito = self.repo.eliminar_fisico(mascota_id)
        self.auditoria.registrar_evento(
            entidad="MASCOTA",
            operacion="ELIMINAR_FISICO",
            detalles={"id": mascota_id, "nombre": mascota.nombre},
        )
        return exito

    def obtener_historial_medico_completo(self, mascota_id: int) -> Dict[str, Any]:
        historial = self.repo.obtener_historial_completo(mascota_id)
        if not historial:
            raise MascotaNoEncontradaError(mascota_id)
        return historial

    def obtener_estadisticas_generales(self) -> List[Dict[str, Any]]:
        return self.repo.obtener_resumen_estadistico()
