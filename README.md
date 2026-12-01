# Tarea 4 - Pruebas Automatizadas con Selenium

Aplicación web funcional de gestión de tareas con operaciones CRUD, pruebas automatizadas con Selenium WebDriver y reporte HTML con capturas automáticas.

## Requisitos

- Python 3.11+
- Google Chrome instalado
- Dependencias de Python:

```bash
pip install -r requirements.txt
```

## Ejecutar la aplicación

```bash
python run.py
```

Luego abre `http://127.0.0.1:5000`.

Usuarios demo:

| Usuario | Contraseña |
|---|---|
| `admin` | `admin123` |
| `docente` | `docente123` |

## Ejecutar las pruebas automatizadas

```bash
python run_tests.py
```

El comando:

- levanta la aplicación Flask en un puerto local temporal;
- ejecuta 15 pruebas Selenium en Chrome headless;
- guarda capturas en `screenshots/`;
- genera `reports/reporte_pruebas.html` con resultados y capturas.

## Historias de usuario cubiertas

1. Inicio de sesión
2. Crear tarea
3. Listar tareas
4. Actualizar tarea
5. Eliminar tarea

Para cada flujo hay prueba de camino feliz, prueba negativa y prueba de límites.

## Estructura

```text
app/                  Aplicación Flask
  database.py         Persistencia SQLite
  templates/          Vistas HTML
tests/
  test_selenium.py    Pruebas automatizadas
  reporting.py        Reporte HTML y capturas
historias_usuario.md  Historias para copiar a Jira/Azure DevOps
run.py                Ejecuta la aplicación
run_tests.py          Ejecuta pruebas y genera reporte
```

## Entregables pendientes fuera del repositorio

El enunciado también exige enlaces públicos a:

- repositorio GitHub;
- tablero Jira o Azure DevOps con historias y criterios;
- video demostrativo público en YouTube o OneDrive.

`historias_usuario.md` contiene el contenido base para cargar en el tablero.
