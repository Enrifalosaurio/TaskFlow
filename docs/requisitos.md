# Requisitos funcionales (núcleo, imprescindible)
- RF-01 : Crear una tarea con título (obligatorio), descripción, prioridad (alta/media/baja) y fecha límite.
- RF-02 : Listar todas las tareas ordenadas por fecha límite.
- RF-03 : Editar una tarea existente.
- RF-04 : Eliminar una tarea (con confirmación).
- RF-05 : Marcar una tarea como completada / pendiente.
- RF-06 : Filtrar por estado (todas/pendientes/completadas) y por prioridad.
- RF-07 : Resaltar visualmente las tareas vencidas o que vencen en 48 h.
- RF-08 : Persistencia en SQLite: los datos sobreviven a reiniciar la app.
- RF-09 : Búsqueda por texto en título y descripción.
- RF-10 : Categorías o etiquetas (Universidad, Trabajo, Personal).
- RF-11 : Panel de estadísticas: % completadas y tareas por prioridad (Chart.js).
- RF-12 : Exportar tareas a CSV.

# Requisitos no funcionales

- RNF-01: Arranca en local con `pip install -r requirements.txt` y `uvicorn main:app --reload`.
- RNF-02: Validación de formularios en servidor (título vacío, fecha inválida) con mensajes claros.
- RNF-03: Interfaz responsive (Bootstrap).
- RNF-04: Código organizado (modelos, rutas, plantillas separados) y comentado.