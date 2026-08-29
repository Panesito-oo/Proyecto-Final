# Resolucion de Conflictos en Git (CONFLICTOS.md)

En este documento se describe el caso de un conflicto de integracion (merge conflict) ocurrido durante el desarrollo del sistema de cuidado de mascotas, especificamente en la capa de servicios (`services/vacuna_service.py`).

---

## 1. Contexto y Ramas Utilizadas

El trabajo se dividio en tres ramas de funcionalidad (feature branches):
1. `feature/modelos-y-bd`: Creacion de la base de datos MySQL, modelos y repositorios.
2. `feature/reglas-negocio`: Validaciones de fechas y la regla de intervalo minimo entre vacunas (`VacunaPrematuraError`).
3. `feature/alertas-vacunas`: Calculo automatico de la proxima dosis y vigencia de las vacunas.

---

## 2. Origen del Conflicto

El conflicto ocurrio al intentar fusionar las ramas `feature/reglas-negocio` y `feature/alertas-vacunas` hacia `main`, ya que en ambas ramas se modifico el mismo bloque de codigo dentro de la funcion `registrar_vacuna` en el archivo `services/vacuna_service.py`.

### Cambio en la rama `main` (proveniente de `feature/reglas-negocio`):
En esta rama se agrego soporte para que el intervalo de dias pudiera ser personalizado por parametro o leido del archivo de configuracion:

```python
# services/vacuna_service.py en main
if intervalo_minimo_dias is None:
    intervalo = self._obtener_intervalo_por_defecto(tipo_val)
else:
    intervalo = validar_entero_positivo(intervalo_minimo_dias, "Intervalo minimo")

nueva_vacuna = Vacuna(
    id=None,
    mascota_id=mascota_id,
    tipo=tipo_val,
    fecha_aplicada=fecha_val,
    intervalo_minimo_dias=intervalo,
)
```

Commit realizado:
```bash
git checkout main
git add services/vacuna_service.py
git commit -m "feat: soporte para intervalos de vacunacion personalizados"
```

### Cambio en la rama `feature/alertas-vacunas`:
Paralelamente, en la rama `feature/alertas-vacunas`, se trabajo en el calculo de la fecha de la proxima dosis utilizando `timedelta` para alimentar el panel de alertas:

```python
# services/vacuna_service.py en feature/alertas-vacunas
proxima_dosis_str = (fecha_aplicada_dt + timedelta(days=180)).strftime("%Y-%m-%d")

nueva_vacuna = Vacuna(
    id=None,
    mascota_id=mascota_id,
    tipo=tipo_val,
    fecha_aplicada=fecha_val,
    intervalo_minimo_dias=180,
    proxima_dosis=proxima_dosis_str,
)
```

Commit realizado:
```bash
git checkout feature/alertas-vacunas
git add services/vacuna_service.py
git commit -m "feat: calculo automatico de proxima dosis para alertas"
```

---

## 3. Aparicion del Conflicto

Estando posicionados en la rama `main`, se ejecuto la orden de fusion:

```bash
git checkout main
git merge feature/alertas-vacunas
```

### Mensaje emitido por Git:
```text
Auto-merging services/vacuna_service.py
CONFLICT (content): Merge conflict in services/vacuna_service.py
Automatic merge failed; fix conflicts and then commit the result.
```

Al revisar el estado del repositorio con `git status`:
```text
On branch main
You have unmerged paths.
  (fix conflicts and run "git commit")

Unmerged paths:
  (use "git add <file>..." to mark resolution)
	both modified:   services/vacuna_service.py
```

---

## 4. Analisis del Conflicto en el Codigo

Al abrir `services/vacuna_service.py`, Git delimito las diferencias de la siguiente manera:

```python
<<<<<<< HEAD
        if intervalo_minimo_dias is None:
            intervalo = self._obtener_intervalo_por_defecto(tipo_val)
        else:
            intervalo = validar_entero_positivo(intervalo_minimo_dias, "Intervalo minimo")

        nueva_vacuna = Vacuna(
            id=None,
            mascota_id=mascota_id,
            tipo=tipo_val,
            fecha_aplicada=fecha_val,
            intervalo_minimo_dias=intervalo,
        )
=======
        proxima_dosis_str = (fecha_aplicada_dt + timedelta(days=180)).strftime("%Y-%m-%d")

        nueva_vacuna = Vacuna(
            id=None,
            mascota_id=mascota_id,
            tipo=tipo_val,
            fecha_aplicada=fecha_val,
            intervalo_minimo_dias=180,
            proxima_dosis=proxima_dosis_str,
        )
>>>>>>> feature/alertas-vacunas
```

---

## 5. Solucion Aplicada

Para resolver el conflicto se integraron ambas soluciones:
1. Se conservo la validacion y asignacion del intervalo dinamico (`intervalo`).
2. Se utilizo la variable `intervalo` para calcular dinamicamente la fecha de `proxima_dosis_str` con `timedelta(days=intervalo)`.
3. Se elimino el valor fijo de 180 dias y se retiraron los marcadores `<<<<<<< HEAD`, `=======` y `>>>>>>> feature/alertas-vacunas`.

### Codigo final corregido:
```python
        if intervalo_minimo_dias is None:
            intervalo = self._obtener_intervalo_por_defecto(tipo_val)
        else:
            intervalo = validar_entero_positivo(intervalo_minimo_dias, "Intervalo minimo")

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
```

---

## 6. Confirmacion del Merge

Una vez editado el archivo, se agregaron los cambios al area de preparacion y se registro el commit de fusion:

```bash
git add services/vacuna_service.py
git commit -m "merge: unificar logica de intervalos dinamicos y calculo de proxima dosis"
```

### Historial de commits resultante:
```bash
git log --oneline --graph
```

```text
*   7a9c1e2 (HEAD -> main) merge: unificar logica de intervalos dinamicos y calculo de proxima dosis
|\  
| * b3f4d1a (feature/alertas-vacunas) feat: calculo automatico de proxima dosis para alertas
* | c8e2f90 feat: soporte para intervalos de vacunacion personalizados
|/  
* 4d1e8a0 feat: estructura inicial con modelos y repositorios
```
