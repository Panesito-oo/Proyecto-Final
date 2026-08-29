class MascotaError(Exception):
    """Excepción base para errores de negocio del sistema."""
    pass


class VacunaPrematuraError(MascotaError):
    def __init__(self, mensaje: str, dias_transcurridos: int = 0, intervalo_minimo: int = 0):
        super().__init__(mensaje)
        self.dias_transcurridos = dias_transcurridos
        self.intervalo_minimo = intervalo_minimo


class MascotaNoEncontradaError(MascotaError):
    def __init__(self, mascota_id: int):
        super().__init__(f"No se encontró la mascota con ID {mascota_id}.")
        self.mascota_id = mascota_id


class MascotaInactivaError(MascotaError):
    def __init__(self, mascota_id: int, nombre: str = ""):
        detalle = f" '{nombre}'" if nombre else ""
        super().__init__(f"La mascota{detalle} (ID: {mascota_id}) se encuentra inactiva.")
        self.mascota_id = mascota_id


class FechaInvalidaError(MascotaError):
    pass


class DatoInvalidoError(MascotaError):
    pass


class ExportacionError(MascotaError):
    pass
