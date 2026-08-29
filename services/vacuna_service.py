import json
import os
from datetime import datetime, timedelta, date
from typing import List, Optional
from models.vacuna import Vacuna
from repositories.vacuna_repository import VacunaRepository
from repositories.mascota_repository import MascotaRepository
from services.auditoria_service import AuditoriaService
from exceptions.errores_dominio import (
    VacunaPrematuraError,
    MascotaNoEncontradaError,
    MascotaInactivaError,
    FechaInvalidaError,
    DatoInvalidoError,
)
from utils.validadores import validar_fecha, validar_texto, validar_entero_positivo

CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config.json"
)


class VacunaService:
    def __init__(
        self,
        vacuna_repo: VacunaRepository = None,
        mascota_repo: MascotaRepository = None,
        auditoria_service: AuditoriaService = None,
        config_path: str = CONFIG_PATH,
    ):
        self.repo = vacuna_repo or VacunaRepository()
        self.mascota_repo = mascota_repo or MascotaRepository()
        self.auditoria = auditoria_service or AuditoriaService()
        self.config_path = config_path

    def _obtener_intervalo_por_defecto(self, tipo_vacuna: str) -> int:
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    intervalos = config.get("intervalos_vacunas_dias", {})
                    for k, v in intervalos.items():
                        if k.lower() == tipo_vacuna.strip().lower():
                            return int(v)
                    return int(intervalos.get("General", 180))
        except Exception:
            pass
        return 180

    def registrar_vacuna(
        self,
        mascota_id: int,
        tipo: str,
        fecha_aplicada: str,
        intervalo_minimo_dias: Optional[int] = None,
    ) -> Vacuna:
        mascota = self.mascota_repo.obtener_por_id(mascota_id)
        if not mascota:
            raise MascotaNoEncontradaError(mascota_id)
        if not mascota.activo:
            raise MascotaInactivaError(mascota_id, mascota.nombre)

        tipo_val = validar_texto(tipo, "Tipo de vacuna", min_len=3).title()
        fecha_val = validar_fecha(fecha_aplicada, "Fecha aplicada", permitir_futura=False)
        fecha_aplicada_dt = datetime.strptime(fecha_val, "%Y-%m-%d").date()
        
        # Validar contra fecha nacimiento
        if isinstance(mascota.fecha_nacimiento, (datetime, date)):
            fn_dt = mascota.fecha_nacimiento if isinstance(mascota.fecha_nacimiento, date) else mascota.fecha_nacimiento.date()
        else:
            fn_dt = datetime.strptime(str(mascota.fecha_nacimiento), "%Y-%m-%d").date()

        if fecha_aplicada_dt < fn_dt:
            raise FechaInvalidaError(f"La fecha de vacuna ({fecha_val}) no puede ser previa al nacimiento ({mascota.fecha_nacimiento}).")

        if intervalo_minimo_dias is None:
            intervalo = self._obtener_intervalo_por_defecto(tipo_val)
        else:
            intervalo = validar_entero_positivo(intervalo_minimo_dias, "Intervalo mínimo de días", min_val=1)

        # Regla de negocio: validar intervalo contra última dosis registrada
        ultima_vacuna = self.repo.obtener_ultima_por_tipo(mascota_id, tipo_val)
        if ultima_vacuna:
            if isinstance(ultima_vacuna.fecha_aplicada, (datetime, date)):
                ultima_dt = ultima_vacuna.fecha_aplicada if isinstance(ultima_vacuna.fecha_aplicada, date) else ultima_vacuna.fecha_aplicada.date()
            else:
                ultima_dt = datetime.strptime(str(ultima_vacuna.fecha_aplicada), "%Y-%m-%d").date()

            dias_transcurridos = (fecha_aplicada_dt - ultima_dt).days
            if dias_transcurridos < 0:
                raise FechaInvalidaError(f"La fecha ingresada es anterior a la última dosis ({ultima_vacuna.fecha_aplicada}).")

            if dias_transcurridos < ultima_vacuna.intervalo_minimo_dias:
                raise VacunaPrematuraError(
                    f"No pueden pasar menos de {ultima_vacuna.intervalo_minimo_dias} días entre dosis de '{tipo_val}'. "
                    f"Última aplicada hace {dias_transcurridos} días (el {ultima_vacuna.fecha_aplicada}).",
                    dias_transcurridos=dias_transcurridos,
                    intervalo_minimo=ultima_vacuna.intervalo_minimo_dias,
                )

        proxima_dosis_str = (fecha_aplicada_dt + timedelta(days=intervalo)).strftime("%Y-%m-%d")

        nueva_vacuna = Vacuna(
            id=None,
            mascota_id=mascota_id,
            tipo=tipo_val,
            fecha_aplicada=fecha_val,
            intervalo_minimo_dias=intervalo,
            proxima_dosis=proxima_dosis_str,
            nombre_mascota=mascota.nombre,
        )

        creada = self.repo.crear(nueva_vacuna)
        self.auditoria.registrar_evento(
            entidad="VACUNA",
            operacion="CREAR",
            detalles={"id": creada.id, "mascota_id": mascota_id, "tipo": creada.tipo, "fecha": creada.fecha_aplicada},
        )
        return creada

    def listar_por_mascota(self, mascota_id: int) -> List[Vacuna]:
        self.mascota_repo.obtener_por_id(mascota_id)
        return self.repo.obtener_por_mascota(mascota_id)

    def listar_todas(self) -> List[Vacuna]:
        return self.repo.obtener_todas()

    def eliminar_vacuna(self, vacuna_id: int) -> bool:
        vacuna = self.repo.obtener_por_id(vacuna_id)
        if not vacuna:
            raise DatoInvalidoError(f"No existe vacuna con ID {vacuna_id}.")

        exito = self.repo.eliminar(vacuna_id)
        self.auditoria.registrar_evento(
            entidad="VACUNA",
            operacion="ELIMINAR",
            detalles={"id": vacuna_id, "tipo": vacuna.tipo, "mascota_id": vacuna.mascota_id},
        )
        return exito

    def obtener_alertas_vigencia(self) -> List[Vacuna]:
        return self.repo.obtener_alertas_vacunacion()
