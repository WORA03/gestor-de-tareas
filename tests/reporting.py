import html
import re
import shutil
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports"
SCREENSHOTS_DIR = ROOT / "screenshots"
REPORT_PATH = REPORT_DIR / "reporte_pruebas.html"

STORIES = {
    "1": "Inicio de sesión",
    "2": "Crear tarea",
    "3": "Listar tareas",
    "4": "Actualizar tarea",
    "5": "Eliminar tarea",
}

TEST_TYPES = {
    "camino_feliz": "Camino feliz",
    "prueba_negativa": "Prueba negativa",
    "prueba_limites": "Prueba de límites",
}


class HTMLTestResult(unittest.TextTestResult):
    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.records = []
        self._start_times = {}

    def startTest(self, test):
        super().startTest(test)
        self._start_times[test.id()] = time.time()

    def _record(self, test, status, err=None):
        started = self._start_times.get(test.id(), time.time())
        self.records.append(
            {
                "id": test.id(),
                "method": getattr(test, "_testMethodName", None) or test.id(),
                "status": status,
                "duration": time.time() - started,
                "screenshot": getattr(test, "screenshot_path", None),
                "traceback": self._exc_info_to_string(err, test) if err else "",
            }
        )

    def addSuccess(self, test):
        super().addSuccess(test)
        self._record(test, "EXITOSO")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._record(test, "FALLIDO", err)

    def addError(self, test, err):
        super().addError(test, err)
        self._record(test, "ERROR", err)

    @staticmethod
    def _metadata(method_name):
        story_match = re.search(r"us(\d+)", method_name)
        type_match = re.search(r"(camino_feliz|prueba_negativa|prueba_limites)", method_name)
        story_id = story_match.group(1) if story_match else "-"
        test_type = type_match.group(1) if type_match else "-"
        return STORIES.get(story_id, "Sin historia"), TEST_TYPES.get(test_type, "Sin tipo")

    def write_report(self, report_path=REPORT_PATH):
        report_path = Path(report_path)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        screenshot_output_dir = report_path.parent / "screenshots"
        screenshot_output_dir.mkdir(parents=True, exist_ok=True)

        rows = []
        for index, record in enumerate(self.records, start=1):
            story, test_type = self._metadata(record["method"])
            screenshot_name = ""
            screenshot_src = ""
            screenshot_path = record.get("screenshot")
            if screenshot_path:
                source = Path(screenshot_path)
                if source.exists():
                    screenshot_name = source.name
                    shutil.copy2(source, screenshot_output_dir / source.name)
                    screenshot_src = f"screenshots/{html.escape(source.name)}"

            status_class = {
                "EXITOSO": "success",
                "FALLIDO": "failure",
                "ERROR": "error",
            }.get(record["status"], "unknown")

            error_html = ""
            if record["traceback"]:
                error_html = f"<pre>{html.escape(record['traceback'])}</pre>"

            screenshot_html = ""
            if screenshot_src:
                screenshot_html = f'<a href="{screenshot_src}" target="_blank"><img src="{screenshot_src}" alt="captura {index}"></a>'
            else:
                screenshot_html = '<span class="muted">Sin captura</span>'

            rows.append(
                f"""
                <tr>
                    <td>{index}</td>
                    <td>{html.escape(record['id'])}</td>
                    <td>{html.escape(story)}</td>
                    <td>{html.escape(test_type)}</td>
                    <td><span class="badge {status_class}">{html.escape(record['status'])}</span></td>
                    <td>{record['duration']:.2f} s</td>
                    <td class="screenshot">{screenshot_html}</td>
                    <td class="error">{error_html}</td>
                </tr>
                """
            )

        successful = sum(1 for record in self.records if record["status"] == "EXITOSO")
        failed = sum(1 for record in self.records if record["status"] == "FALLIDO")
        errors = sum(1 for record in self.records if record["status"] == "ERROR")
        total = len(self.records)

        document = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reporte de pruebas automatizadas</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 24px; background: #f5f7fa; color: #17202a; }}
        h1 {{ margin-bottom: 4px; }}
        .summary {{ display: flex; gap: 16px; margin: 18px 0; flex-wrap: wrap; }}
        .card {{ background: #fff; border-radius: 10px; padding: 14px 18px; box-shadow: 0 2px 8px rgba(0,0,0,.08); }}
        table {{ width: 100%; border-collapse: collapse; background: #fff; border-radius: 10px; overflow: hidden; }}
        th, td {{ border-bottom: 1px solid #e5e7eb; padding: 10px; text-align: left; vertical-align: top; }}
        th {{ background: #1f3b57; color: #fff; }}
        .badge {{ padding: 4px 8px; border-radius: 999px; font-weight: bold; font-size: .85rem; }}
        .success {{ background: #dcfce7; color: #166534; }}
        .failure {{ background: #fee2e2; color: #991b1b; }}
        .error {{ background: #fef3c7; color: #92400e; }}
        .screenshot img {{ max-width: 220px; border: 1px solid #d1d5db; border-radius: 6px; }}
        pre {{ white-space: pre-wrap; font-size: .8rem; max-width: 520px; }}
        .muted {{ color: #6b7280; }}
    </style>
</head>
<body>
    <h1>Reporte de pruebas automatizadas</h1>
    <p>Proyecto: Gestor de Tareas - Tarea 4: Pruebas Automatizadas con Selenium</p>
    <div class="summary">
        <div class="card"><strong>Total</strong><br>{total}</div>
        <div class="card"><strong>Exitosas</strong><br>{successful}</div>
        <div class="card"><strong>Fallidas</strong><br>{failed}</div>
        <div class="card"><strong>Errores</strong><br>{errors}</div>
    </div>
    <table>
        <thead>
            <tr>
                <th>#</th>
                <th>Prueba</th>
                <th>Historia de usuario</th>
                <th>Tipo de prueba</th>
                <th>Resultado</th>
                <th>Duración</th>
                <th>Captura</th>
                <th>Error</th>
            </tr>
        </thead>
        <tbody>
            {''.join(rows)}
        </tbody>
    </table>
</body>
</html>
"""
        report_path.write_text(document, encoding="utf-8")
        print(f"\nReporte HTML generado en: {report_path}")
