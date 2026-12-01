# Historias de usuario

Estas historias deben copiarse al tablero de Jira o Azure DevOps con sus criterios de aceptación y rechazo antes de la entrega.

## US1 - Inicio de sesión

**Como** usuario registrado  
**quiero** iniciar sesión con usuario y contraseña  
**para** acceder al gestor de tareas.

### Criterios de aceptación
- El usuario puede ingresar con credenciales válidas.
- El sistema muestra el dashboard después de autenticarse.
- Se muestran mensajes claros cuando las credenciales son inválidas.

### Criterios de rechazo
- No se permite acceder al dashboard sin sesión.
- Credenciales vacías o incorrectas no autentican al usuario.

## US2 - Crear tarea

**Como** usuario autenticado  
**quiero** crear una tarea con título, descripción, prioridad y estado  
**para** registrar nuevas actividades.

### Criterios de aceptación
- Se crea una tarea cuando el título es válido.
- La tarea aparece inmediatamente en la lista del dashboard.
- Se permite definir prioridad y estado.

### Criterios de rechazo
- No se crea una tarea si el título está vacío.
- El título no puede superar 100 caracteres.
- La descripción no puede superar 500 caracteres.

## US3 - Listar tareas

**Como** usuario autenticado  
**quiero** ver todas las tareas registradas  
**para** consultar su información.

### Criterios de aceptación
- El dashboard muestra todas las tareas ordenadas por ID.
- Se muestran título, descripción, prioridad, estado y acciones.
- Si no existen tareas, se muestra un mensaje de lista vacía.

### Criterios de rechazo
- Un usuario no autenticado no puede consultar el dashboard.

## US4 - Actualizar tarea

**Como** usuario autenticado  
**quiero** editar una tarea existente  
**para** mantener la información actualizada.

### Criterios de aceptación
- Se puede modificar título, descripción, prioridad y estado.
- Los cambios se reflejan en la lista después de guardar.
- El sistema rechaza títulos vacíos o inválidos.

### Criterios de rechazo
- No se puede actualizar una tarea inexistente.
- Un título vacío no debe guardar cambios.

## US5 - Eliminar tarea

**Como** usuario autenticado  
**quiero** eliminar una tarea  
**para** quitar registros que ya no necesito.

### Criterios de aceptación
- La tarea seleccionada se elimina de la base de datos y de la lista.
- Si era la última tarea, se muestra el estado vacío.
- Las demás tareas permanecen sin cambios.

### Criterios de rechazo
- No se puede eliminar una tarea inexistente.
