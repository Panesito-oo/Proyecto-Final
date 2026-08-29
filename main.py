import sys
import os
import mysql.connector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from repositories.db import inicializar
from repositories.mascota_repository import MascotaRepository
from repositories.vacuna_repository import VacunaRepository
from repositories.visita_repository import VisitaRepository
from services.auditoria_service import AuditoriaService
from services.mascota_service import MascotaService
from services.vacuna_service import VacunaService
from services.visita_service import VisitaService
from services.reporte_service import ReporteService

from exceptions.errores_dominio import (
    VacunaPrematuraError,
    MascotaNoEncontradaError,
    MascotaInactivaError,
    FechaInvalidaError,
    DatoInvalidoError,
    ExportacionError,
)
from utils.consola import (
    limpiar_pantalla,
    imprimir_encabezado,
    imprimir_exito,
    imprimir_alerta,
    imprimir_error,
    imprimir_info,
    formatear_tabla,
    pausar,
)


class SistemaMascotasApp:
    def __init__(self):
        try:
            inicializar()
        except mysql.connector.Error as e:
            imprimir_error(f"Error al conectar con MySQL: {e}")
            imprimir_info("Verifique que MySQL esté corriendo con usuario 'root' y contraseña 'root'.")
            sys.exit(1)

        self.mascota_repo = MascotaRepository()
        self.vacuna_repo = VacunaRepository()
        self.visita_repo = VisitaRepository()
        self.auditoria_service = AuditoriaService()

        self.mascota_service = MascotaService(self.mascota_repo, self.auditoria_service)
        self.vacuna_service = VacunaService(self.vacuna_repo, self.mascota_repo, self.auditoria_service)
        self.visita_service = VisitaService(self.visita_repo, self.mascota_repo, self.auditoria_service)
        self.reporte_service = ReporteService(
            self.mascota_repo, self.vacuna_repo, self.visita_repo, self.auditoria_service
        )

    def ejecutar(self):
        while True:
            limpiar_pantalla()
            imprimir_encabezado("SISTEMA DE CUIDADO DE MASCOTAS")
            print("1. Gestion de Mascotas (CRUD)")
            print("2. Esquema de Vacunacion")
            print("3. Consultas Veterinarias")
            print("4. Reportes y Estadisticas (SQL / Auditoria)")
            print("5. Exportacion de Datos (CSV / JSON)")
            print("6. Salir")
            print("-" * 68)

            opcion = input("Seleccione una opcion (1-6): ").strip()

            if opcion == "1":
                self.menu_mascotas()
            elif opcion == "2":
                self.menu_vacunas()
            elif opcion == "3":
                self.menu_visitas()
            elif opcion == "4":
                self.menu_reportes()
            elif opcion == "5":
                self.menu_exportacion()
            elif opcion == "6":
                imprimir_info("Saliendo del sistema...")
                break
            else:
                imprimir_alerta("Opcion no valida.")
                pausar()

    # --- MENU MASCOTAS ---
    def menu_mascotas(self):
        while True:
            limpiar_pantalla()
            imprimir_encabezado("GESTION DE MASCOTAS")
            print("1. Registrar nueva mascota")
            print("2. Listar todas las mascotas")
            print("3. Consultar expediente / historial de una mascota")
            print("4. Modificar datos de una mascota")
            print("5. Dar de baja (baja logica)")
            print("6. Reactivar mascota")
            print("7. Eliminar mascota permanentemente")
            print("0. Volver")
            print("-" * 68)

            opcion = input("Seleccione una opcion: ").strip()
            if opcion == "1":
                self.registrar_mascota()
            elif opcion == "2":
                self.listar_mascotas()
            elif opcion == "3":
                self.consultar_expediente()
            elif opcion == "4":
                self.modificar_mascota()
            elif opcion == "5":
                self.baja_mascota()
            elif opcion == "6":
                self.reactivar_mascota()
            elif opcion == "7":
                self.eliminar_mascota()
            elif opcion == "0":
                break
            else:
                imprimir_alerta("Opcion invalida.")
                pausar()

    def registrar_mascota(self):
        imprimir_encabezado("REGISTRAR MASCOTA")
        try:
            nombre = input("Nombre: ").strip()
            especie = input("Especie (Perro, Gato, Ave, etc.): ").strip()
            raza = input("Raza (opcional): ").strip()
            fecha_nac = input("Fecha de nacimiento (AAAA-MM-DD): ").strip()

            m = self.mascota_service.registrar_mascota(
                nombre=nombre,
                especie=especie,
                fecha_nacimiento=fecha_nac,
                raza=raza if raza else None,
            )
            imprimir_exito(f"Mascota '{m.nombre}' registrada con ID #{m.id} (Edad: {m.calcular_edad()}).")
        except (FechaInvalidaError, DatoInvalidoError) as e:
            imprimir_error(str(e))
        except mysql.connector.Error as e:
            imprimir_error(f"Error en base de datos: {e}")
        pausar()

    def listar_mascotas(self):
        imprimir_encabezado("LISTADO DE MASCOTAS")
        try:
            mascotas = self.mascota_service.listar_mascotas()
            columnas = ["ID", "Nombre", "Especie", "Raza", "Nacimiento", "Edad", "Estado"]
            filas = [
                [m.id, m.nombre, m.especie, m.raza or "Mestizo", m.fecha_nacimiento, m.calcular_edad(), "Activo" if m.activo else "Inactivo"]
                for m in mascotas
            ]
            formatear_tabla(columnas, filas, "Catalogo de Mascotas")
        except mysql.connector.Error as e:
            imprimir_error(f"Error en base de datos: {e}")
        pausar()

    def consultar_expediente(self):
        imprimir_encabezado("EXPEDIENTE DE MASCOTA")
        try:
            mascota_id = int(input("Ingrese ID de la mascota: ").strip())
            historial = self.mascota_service.obtener_historial_medico_completo(mascota_id)
            m = historial["mascota"]

            print(f"\nDatos Generales: #{m.id} - {m.nombre} | {m.especie} ({m.raza or 'Mestizo'})")
            print(f"Nacimiento: {m.fecha_nacimiento} | Edad: {m.calcular_edad()} | Estado: {'Activo' if m.activo else 'Inactivo'}")

            print(f"\n--- Vacunas Aplicadas ({len(historial['vacunas'])}) ---")
            if historial["vacunas"]:
                cols_v = ["ID", "Vacuna", "Fecha Aplicada", "Intervalo (Dias)", "Proxima Dosis", "Estado"]
                filas_v = [[v.id, v.tipo, v.fecha_aplicada, v.intervalo_minimo_dias, v.proxima_dosis or "-", v.estado_vigencia()] for v in historial["vacunas"]]
                formatear_tabla(cols_v, filas_v)
            else:
                print("No tiene vacunas registradas.")

            print(f"\n--- Consultas Medicas ({len(historial['visitas'])}) ---")
            if historial["visitas"]:
                cols_vis = ["ID", "Fecha", "Motivo", "Diagnostico", "Costo"]
                filas_vis = [[vis.id, vis.fecha, vis.motivo, vis.diagnostico or "Sin observaciones", f"${vis.costo:.2f}"] for vis in historial["visitas"]]
                formatear_tabla(cols_vis, filas_vis)
                print(f"Gasto Total en Consultas: ${historial['total_gasto']:.2f}")
            else:
                print("No tiene consultas medicas registradas.")

        except ValueError:
            imprimir_error("El ID debe ser un numero entero.")
        except MascotaNoEncontradaError as e:
            imprimir_error(str(e))
        except mysql.connector.Error as e:
            imprimir_error(f"Error en base de datos: {e}")
        pausar()

    def modificar_mascota(self):
        imprimir_encabezado("MODIFICAR MASCOTA")
        try:
            mascota_id = int(input("ID de la mascota a modificar: ").strip())
            actual = self.mascota_service.consultar_por_id(mascota_id)
            print(f"Modificando a: {actual.nombre} ({actual.especie}) - Presione Enter para conservar valor actual.\n")

            nuevo_nombre = input(f"Nombre [{actual.nombre}]: ").strip()
            nueva_especie = input(f"Especie [{actual.especie}]: ").strip()
            nueva_raza = input(f"Raza [{actual.raza or 'Sin especificar'}]: ").strip()
            nueva_fecha = input(f"Nacimiento [{actual.fecha_nacimiento}]: ").strip()

            self.mascota_service.modificar_mascota(
                mascota_id=mascota_id,
                nombre=nuevo_nombre if nuevo_nombre else None,
                especie=nueva_especie if nueva_especie else None,
                raza=nueva_raza if nueva_raza else None,
                fecha_nacimiento=nueva_fecha if nueva_fecha else None,
            )
            imprimir_exito(f"Mascota #{mascota_id} actualizada.")
        except ValueError:
            imprimir_error("El ID debe ser un numero entero.")
        except (MascotaNoEncontradaError, FechaInvalidaError, DatoInvalidoError) as e:
            imprimir_error(str(e))
        except mysql.connector.Error as e:
            imprimir_error(f"Error en base de datos: {e}")
        pausar()

    def baja_mascota(self):
        imprimir_encabezado("BAJA LOGICA DE MASCOTA")
        try:
            mascota_id = int(input("ID de la mascota a dar de baja: ").strip())
            m = self.mascota_service.consultar_por_id(mascota_id)
            confirmar = input(f"Desea dar de baja a '{m.nombre}'? (s/N): ").strip().lower()
            if confirmar == "s":
                self.mascota_service.dar_de_baja(mascota_id)
                imprimir_exito(f"Mascota '{m.nombre}' dada de baja.")
            else:
                imprimir_info("Operacion cancelada.")
        except ValueError:
            imprimir_error("El ID debe ser un numero entero.")
        except MascotaNoEncontradaError as e:
            imprimir_error(str(e))
        pausar()

    def reactivar_mascota(self):
        imprimir_encabezado("REACTIVAR MASCOTA")
        try:
            mascota_id = int(input("ID de la mascota a reactivar: ").strip())
            m = self.mascota_service.consultar_por_id(mascota_id)
            self.mascota_service.reactivar_mascota(mascota_id)
            imprimir_exito(f"Mascota '{m.nombre}' reactivada.")
        except ValueError:
            imprimir_error("El ID debe ser un numero entero.")
        except MascotaNoEncontradaError as e:
            imprimir_error(str(e))
        pausar()

    def eliminar_mascota(self):
        imprimir_encabezado("ELIMINAR MASCOTA (FISICO)")
        try:
            mascota_id = int(input("ID de la mascota a eliminar permanentemente: ").strip())
            m = self.mascota_service.consultar_por_id(mascota_id)
            print(f"AVISO: Se eliminara a '{m.nombre}' y todas sus vacunas/visitas asociadas.")
            confirmar = input("Escriba 'ELIMINAR' para confirmar: ").strip()
            if confirmar == "ELIMINAR":
                self.mascota_service.eliminar_permanente(mascota_id)
                imprimir_exito(f"Mascota #{mascota_id} eliminada permanentemente.")
            else:
                imprimir_info("Operacion cancelada.")
        except ValueError:
            imprimir_error("El ID debe ser un numero entero.")
        except MascotaNoEncontradaError as e:
            imprimir_error(str(e))
        except mysql.connector.Error as e:
            imprimir_error(f"Error en base de datos: {e}")
        pausar()

    # --- MENU VACUNAS ---
    def menu_vacunas(self):
        while True:
            limpiar_pantalla()
            imprimir_encabezado("CONTROL DE VACUNAS")
            print("1. Aplicar vacuna a mascota")
            print("2. Historial de vacunas de una mascota")
            print("3. Listar todas las vacunas registradas")
            print("4. Panel de alertas de vacunacion (vencidas o por vencer)")
            print("5. Eliminar registro de vacuna")
            print("0. Volver")
            print("-" * 68)

            opcion = input("Seleccione una opcion: ").strip()
            if opcion == "1":
                self.aplicar_vacuna()
            elif opcion == "2":
                self.historial_vacunas()
            elif opcion == "3":
                self.listar_todas_vacunas()
            elif opcion == "4":
                self.alertas_vacunacion()
            elif opcion == "5":
                self.eliminar_vacuna()
            elif opcion == "0":
                break
            else:
                imprimir_alerta("Opcion invalida.")
                pausar()

    def aplicar_vacuna(self):
        imprimir_encabezado("APLICAR VACUNA")
        try:
            mascota_id = int(input("ID de la mascota: ").strip())
            tipo = input("Tipo de vacuna (Rabia, Parvovirus, Moquillo, etc.): ").strip()
            fecha_aplicada = input("Fecha de aplicacion (AAAA-MM-DD): ").strip()
            dias_raw = input("Intervalo minimo en dias (presione Enter para usar sugerido): ").strip()

            intervalo = int(dias_raw) if dias_raw else None

            v = self.vacuna_service.registrar_vacuna(
                mascota_id=mascota_id,
                tipo=tipo,
                fecha_aplicada=fecha_aplicada,
                intervalo_minimo_dias=intervalo,
            )
            imprimir_exito(f"Vacuna '{v.tipo}' registrada para mascota #{mascota_id}.")
            print(f"Proxima dosis proyectada: {v.proxima_dosis} (Intervalo: {v.intervalo_minimo_dias} dias)")
        except ValueError:
            imprimir_error("Los campos numericos deben ser enteros validos.")
        except VacunaPrematuraError as e:
            imprimir_error(f"REGLA DE NEGOCIO: {e}")
        except MascotaInactivaError as e:
            imprimir_alerta(str(e))
        except (MascotaNoEncontradaError, FechaInvalidaError, DatoInvalidoError) as e:
            imprimir_error(str(e))
        except mysql.connector.Error as e:
            imprimir_error(f"Error en base de datos: {e}")
        pausar()

    def historial_vacunas(self):
        imprimir_encabezado("HISTORIAL DE VACUNAS POR MASCOTA")
        try:
            mascota_id = int(input("ID de la mascota: ").strip())
            vacunas = self.vacuna_service.listar_por_mascota(mascota_id)
            cols = ["ID", "Mascota", "Tipo", "Fecha Aplicada", "Intervalo", "Proxima Dosis", "Estado"]
            filas = [[v.id, v.nombre_mascota or f"#{v.mascota_id}", v.tipo, v.fecha_aplicada, f"{v.intervalo_minimo_dias} d", v.proxima_dosis or "-", v.estado_vigencia()] for v in vacunas]
            formatear_tabla(cols, filas, f"Vacunas de la Mascota #{mascota_id}")
        except ValueError:
            imprimir_error("El ID debe ser un numero entero.")
        except MascotaNoEncontradaError as e:
            imprimir_error(str(e))
        pausar()

    def listar_todas_vacunas(self):
        imprimir_encabezado("TODAS LAS VACUNAS")
        try:
            vacunas = self.vacuna_service.listar_todas()
            cols = ["ID", "ID Mascota", "Mascota", "Tipo", "Fecha", "Proxima Dosis", "Estado"]
            filas = [[v.id, v.mascota_id, v.nombre_mascota or "N/D", v.tipo, v.fecha_aplicada, v.proxima_dosis or "-", v.estado_vigencia()] for v in vacunas]
            formatear_tabla(cols, filas, "Registro General de Vacunas")
        except mysql.connector.Error as e:
            imprimir_error(f"Error en base de datos: {e}")
        pausar()

    def alertas_vacunacion(self):
        imprimir_encabezado("ALERTAS DE VACUNACION")
        try:
            alertas = self.vacuna_service.obtener_alertas_vigencia()
            cols = ["Mascota", "Tipo Vacuna", "Ultima Dosis", "Proxima Dosis", "Diagnostico"]
            filas = [[f"{a.nombre_mascota} (#{a.mascota_id})", a.tipo, a.fecha_aplicada, a.proxima_dosis, a.estado_vigencia()] for a in alertas]
            formatear_tabla(cols, filas, "Vacunas vencidas o proximas a vencer (30 dias)")
        except mysql.connector.Error as e:
            imprimir_error(f"Error en base de datos: {e}")
        pausar()

    def eliminar_vacuna(self):
        imprimir_encabezado("ELIMINAR VACUNA")
        try:
            vid = int(input("ID del registro de vacuna: ").strip())
            self.vacuna_service.eliminar_vacuna(vid)
            imprimir_exito(f"Vacuna #{vid} eliminada.")
        except ValueError:
            imprimir_error("El ID debe ser entero.")
        except DatoInvalidoError as e:
            imprimir_error(str(e))
        pausar()

    # --- MENU VISITAS ---
    def menu_visitas(self):
        while True:
            limpiar_pantalla()
            imprimir_encabezado("CONSULTAS VETERINARIAS")
            print("1. Registrar nueva consulta medica")
            print("2. Ver consultas de una mascota")
            print("3. Listar todas las consultas")
            print("4. Eliminar consulta")
            print("0. Volver")
            print("-" * 68)

            opcion = input("Seleccione una opcion: ").strip()
            if opcion == "1":
                self.registrar_visita()
            elif opcion == "2":
                self.consultas_mascota()
            elif opcion == "3":
                self.listar_todas_visitas()
            elif opcion == "4":
                self.eliminar_visita()
            elif opcion == "0":
                break
            else:
                imprimir_alerta("Opcion invalida.")
                pausar()

    def registrar_visita(self):
        imprimir_encabezado("REGISTRAR CONSULTA MEDICA")
        try:
            mascota_id = int(input("ID de la mascota: ").strip())
            fecha = input("Fecha de la consulta (AAAA-MM-DD): ").strip()
            motivo = input("Motivo: ").strip()
            diagnostico = input("Diagnostico (opcional): ").strip()
            costo_raw = input("Costo ($): ").strip()

            costo = float(costo_raw) if costo_raw else 0.0

            vis = self.visita_service.registrar_visita(
                mascota_id=mascota_id,
                fecha=fecha,
                motivo=motivo,
                diagnostico=diagnostico if diagnostico else None,
                costo=costo,
            )
            imprimir_exito(f"Consulta registrada para mascota #{mascota_id} por ${vis.costo:.2f}.")
        except ValueError:
            imprimir_error("ID o costo no validos.")
        except MascotaInactivaError as e:
            imprimir_alerta(str(e))
        except (MascotaNoEncontradaError, FechaInvalidaError, DatoInvalidoError) as e:
            imprimir_error(str(e))
        except mysql.connector.Error as e:
            imprimir_error(f"Error en base de datos: {e}")
        pausar()

    def consultas_mascota(self):
        imprimir_encabezado("CONSULTAS POR MASCOTA")
        try:
            mascota_id = int(input("ID de la mascota: ").strip())
            visitas = self.visita_service.listar_por_mascota(mascota_id)
            total = self.visita_service.obtener_total_gastado_mascota(mascota_id)
            cols = ["ID", "Fecha", "Motivo", "Diagnostico", "Costo"]
            filas = [[vis.id, vis.fecha, vis.motivo, vis.diagnostico or "Sin observaciones", f"${vis.costo:.2f}"] for vis in visitas]
            formatear_tabla(cols, filas, f"Consultas de la Mascota #{mascota_id}")
            print(f"Gasto Total Acumulado: ${total:.2f}")
        except ValueError:
            imprimir_error("El ID debe ser entero.")
        except MascotaNoEncontradaError as e:
            imprimir_error(str(e))
        pausar()

    def listar_todas_visitas(self):
        imprimir_encabezado("TODAS LAS CONSULTAS")
        try:
            visitas = self.visita_service.listar_todas()
            cols = ["ID", "Mascota", "Fecha", "Motivo", "Diagnostico", "Costo"]
            filas = [[vis.id, f"{vis.nombre_mascota} (#{vis.mascota_id})", vis.fecha, vis.motivo, vis.diagnostico or "Sin obs.", f"${vis.costo:.2f}"] for vis in visitas]
            formatear_tabla(cols, filas, "Registro General de Consultas")
        except mysql.connector.Error as e:
            imprimir_error(f"Error en base de datos: {e}")
        pausar()

    def eliminar_visita(self):
        imprimir_encabezado("ELIMINAR CONSULTA")
        try:
            vis_id = int(input("ID de la consulta a eliminar: ").strip())
            self.visita_service.eliminar_visita(vis_id)
            imprimir_exito(f"Consulta #{vis_id} eliminada.")
        except ValueError:
            imprimir_error("El ID debe ser entero.")
        except DatoInvalidoError as e:
            imprimir_error(str(e))
        pausar()

    # --- MENU REPORTES Y ESTADISTICAS ---
    def menu_reportes(self):
        while True:
            limpiar_pantalla()
            imprimir_encabezado("REPORTES Y AUDITORIA")
            print("1. Resumen estadistico por especie (GROUP BY / COUNT / SUM / AVG)")
            print("2. Ver historial de auditoria (auditoria.json)")
            print("0. Volver")
            print("-" * 68)

            opcion = input("Seleccione una opcion: ").strip()
            if opcion == "1":
                self.estadisticas_especie()
            elif opcion == "2":
                self.ver_auditoria()
            elif opcion == "0":
                break
            else:
                imprimir_alerta("Opcion invalida.")
                pausar()

    def estadisticas_especie(self):
        imprimir_encabezado("ESTADISTICAS POR ESPECIE (SQL GROUP BY)")
        try:
            stats = self.mascota_service.obtener_estadisticas_generales()
            cols = ["Especie", "Total Mascotas", "Total Vacunas", "Total Consultas", "Gasto Total ($)", "Promedio Consulta ($)"]
            filas = [[s["especie"], s["total_mascotas"], s["total_vacunas"], s["total_visitas"], f"${s['gasto_total']:.2f}", f"${s['promedio_visita']:.2f}"] for s in stats]
            formatear_tabla(cols, filas, "Consolidado por Especie")
        except mysql.connector.Error as e:
            imprimir_error(f"Error en base de datos: {e}")
        pausar()

    def ver_auditoria(self):
        imprimir_encabezado("REGISTRO DE AUDITORIA (JSON)")
        eventos = self.auditoria_service.leer_historial(limite=15)
        if not eventos:
            print("No hay eventos registrados en la auditoria.")
        else:
            for e in eventos:
                print(f"[{e.get('timestamp')}] {e.get('entidad')} -> {e.get('operacion')}")
                print(f"  Detalles: {e.get('detalles')}")
                print("-" * 50)
        pausar()

    # --- MENU EXPORTACION ---
    def menu_exportacion(self):
        while True:
            limpiar_pantalla()
            imprimir_encabezado("EXPORTACION Y RESPALDOS")
            print("1. Exportar catalogo de mascotas a CSV")
            print("2. Exportar registro de vacunas a CSV")
            print("3. Generar respaldo completo en JSON")
            print("0. Volver")
            print("-" * 68)

            opcion = input("Seleccione una opcion: ").strip()
            if opcion == "1":
                try:
                    ruta = self.reporte_service.exportar_mascotas_csv()
                    imprimir_exito(f"CSV generado: {ruta}")
                except ExportacionError as e:
                    imprimir_error(str(e))
                pausar()
            elif opcion == "2":
                try:
                    ruta = self.reporte_service.exportar_vacunas_csv()
                    imprimir_exito(f"CSV generado: {ruta}")
                except ExportacionError as e:
                    imprimir_error(str(e))
                pausar()
            elif opcion == "3":
                try:
                    ruta = self.reporte_service.generar_respaldo_json()
                    imprimir_exito(f"Respaldo JSON generado: {ruta}")
                except ExportacionError as e:
                    imprimir_error(str(e))
                pausar()
            elif opcion == "0":
                break
            else:
                imprimir_alerta("Opcion invalida.")
                pausar()


def main():
    try:
        app = SistemaMascotasApp()
        app.ejecutar()
    except KeyboardInterrupt:
        print("\nSaliendo del programa...")
        sys.exit(0)


if __name__ == "__main__":
    main()
