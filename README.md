# PetCare - Sistema de Cuidado de Mascotas

Sistema de gestion y seguimiento clinico para cuidado de mascotas desarrollado en Python con persistencia en MySQL.

---

## Estructura del Proyecto

```text
cuidado_mascotas/
├── models/                     # Modelos (@dataclass)
│   ├── mascota.py
│   ├── vacuna.py
│   └── visita.py
├── repositories/               # Acceso a datos (MySQL)
│   ├── db.py                   # Conexion a MySQL
│   ├── mascota_repository.py   # CRUD y consultas con agregaciones
│   ├── vacuna_repository.py    # Persistencia de vacunas e historial
│   └── visita_repository.py    # Persistencia de consultas veterinarias
├── services/                   # Logica y reglas de negocio
│   ├── mascota_service.py      # Validaciones y logica de mascotas
│   ├── vacuna_service.py       # Regla de intervalo minimo (VacunaPrematuraError)
│   ├── visita_service.py       # Registro y calculo de gastos en visitas
│   ├── auditoria_service.py    # Registro de eventos en auditoria.json
│   └── reporte_service.py      # Exportacion a CSV y JSON
├── exceptions/
│   └── errores_dominio.py      # Excepciones personalizadas del dominio
├── utils/
│   ├── consola.py              # Formateo de tablas y menus
│   └── validadores.py          # Validaciones de fechas y datos
├── data/
│   └── reportes/               # Reportes CSV y respaldos JSON generados
├── cuidado_mascotas.sql        # Script de creacion de BD y tablas MySQL
├── config.json                 # Configuracion de intervalos por tipo de vacuna
├── auditoria.json              # Registro de auditoria
├── main.py                     # Punto de entrada
├── CONFLICTOS.md               # Documentacion de resolucion de conflictos Git
└── README.md
```

---

## Configuracion de Base de Datos (MySQL)

El sistema utiliza MySQL con las siguientes credenciales por defecto (configuradas en `repositories/db.py`):

- **Host:** `localhost`
- **Usuario:** `root`
- **Password:** `root`
- **Base de Datos:** `cuidado_mascotas`

Al iniciar la aplicacion (`python main.py`), el sistema ejecuta automaticamente el archivo `cuidado_mascotas.sql` para crear la base de datos y sus tablas con sus respectivas claves foraneas si aun no existen.

Tambien puedes importar el script manualmente en MySQL:
```bash
mysql -u root -p < cuidado_mascotas.sql
```

---

## Tablas y Relaciones

1. **mascotas (Entidad principal)**
   - `id INT AUTO_INCREMENT PRIMARY KEY`
   - `nombre VARCHAR(100)`
   - `especie VARCHAR(50)`
   - `raza VARCHAR(50)`
   - `fecha_nacimiento DATE`
   - `activo TINYINT(1)`
   - `fecha_creacion TIMESTAMP`

2. **vacunas (Relacion 1:N con mascotas)**
   - `id INT AUTO_INCREMENT PRIMARY KEY`
   - `mascota_id INT` (FK -> `mascotas.id` ON DELETE CASCADE)
   - `tipo VARCHAR(50)`
   - `fecha_aplicada DATE`
   - `intervalo_minimo_dias INT`
   - `proxima_dosis DATE`

3. **visitas_veterinarias (Relacion 1:N con mascotas)**
   - `id INT AUTO_INCREMENT PRIMARY KEY`
   - `mascota_id INT` (FK -> `mascotas.id` ON DELETE CASCADE)
   - `fecha DATE`
   - `motivo VARCHAR(255)`
   - `diagnostico TEXT`
   - `costo DECIMAL(10,2)`

---

## Reglas de Negocio y Excepciones

- **VacunaPrematuraError**: Se lanza en `services/vacuna_service.py` si se intenta registrar una dosis antes de que haya transcurrido el intervalo minimo de dias requerido desde la ultima dosis del mismo tipo.
- **MascotaInactivaError**: Impide registrar vacunas o visitas a mascotas que se encuentren dadas de baja.
- **Separacion de excepciones**: Las excepciones se lanzan (`raise`) en los servicios/repositorios y se capturan (`except`) en `main.py` para mostrar mensajes claros al usuario.

---

## Ejecucion

1. Instalar dependencia si no se tiene:
   ```bash
   pip install mysql-connector-python
   ```

2. Correr el programa:
   ```bash
   python main.py
   ```
