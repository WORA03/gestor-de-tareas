import os
import re
import tempfile
import threading
import unittest
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait
from werkzeug.serving import make_server

from app import create_app
from app.database import clear_tasks, get_task, list_tasks

ROOT = Path(__file__).resolve().parents[1]
SCREENSHOTS_DIR = ROOT / "screenshots"


class SeleniumTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fd, cls.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)

        cls.flask_app = create_app(cls.db_path, testing=True)
        cls.server = make_server("127.0.0.1", 0, cls.flask_app, threaded=True)
        cls.port = cls.server.server_port
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

        options = Options()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1366,900")
        cls.driver = webdriver.Chrome(options=options)
        cls.driver.set_window_size(1366, 900)

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "driver", None):
            cls.driver.quit()
        if getattr(cls, "server", None):
            cls.server.shutdown()
            cls.server.server_close()
        if getattr(cls, "thread", None):
            cls.thread.join(timeout=5)
        if getattr(cls, "db_path", None) and os.path.exists(cls.db_path):
            os.remove(cls.db_path)

    def setUp(self):
        clear_tasks(self.db_path)
        self.driver.delete_all_cookies()
        self.wait = WebDriverWait(self.driver, 8)
        self.screenshot_path = None

    def tearDown(self):
        if not getattr(self, "driver", None):
            return
        safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", self._testMethodName)
        SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
        path = SCREENSHOTS_DIR / f"{safe_name}.png"
        try:
            self.driver.save_screenshot(str(path))
            self.screenshot_path = path
        except Exception:
            self.screenshot_path = None

    def url(self, path="/"):
        return f"http://127.0.0.1:{self.port}{path}"

    def wait_for_id(self, element_id):
        return self.wait.until(EC.presence_of_element_located((By.ID, element_id)))

    def login(self, username="admin", password="admin123"):
        self.driver.get(self.url("/login"))
        self.wait_for_id("login-form")
        self.driver.find_element(By.ID, "username").send_keys(username)
        self.driver.find_element(By.ID, "password").send_keys(password)
        self.driver.find_element(By.ID, "login-button").click()
        self.wait_for_id("create-task-form")

    def open_login(self):
        self.driver.get(self.url("/login"))
        self.wait_for_id("login-form")

    def fill_create_form(self, title, description="", priority="medium", status="pending"):
        self.driver.find_element(By.ID, "title").send_keys(title)
        self.driver.find_element(By.ID, "description").send_keys(description)
        Select(self.driver.find_element(By.ID, "priority")).select_by_value(priority)
        Select(self.driver.find_element(By.ID, "status")).select_by_value(status)

    def create_task_ui(self, title, description="", priority="medium", status="pending"):
        self.fill_create_form(title, description, priority, status)
        self.driver.find_element(By.ID, "create-task-button").click()
        self.wait.until(
            lambda driver: title in driver.execute_script("return document.body.innerText")
        )
        return list_tasks(self.db_path)[-1]["id"]

    def fill_edit_form(self, title, description="", priority="medium", status="pending"):
        title_field = self.driver.find_element(By.ID, "edit-title")
        title_field.clear()
        title_field.send_keys(title)

        description_field = self.driver.find_element(By.ID, "edit-description")
        description_field.clear()
        description_field.send_keys(description)

        Select(self.driver.find_element(By.ID, "edit-priority")).select_by_value(priority)
        Select(self.driver.find_element(By.ID, "edit-status")).select_by_value(status)

    def open_edit(self, task_id):
        self.driver.get(self.url(f"/tasks/{task_id}/edit"))
        self.wait_for_id("edit-task-form")

    def delete_task_ui(self, task_id):
        self.driver.find_element(By.ID, f"delete-task-{task_id}").click()
        self.wait.until(lambda driver: not driver.find_elements(By.ID, f"task-row-{task_id}"))

    def test_us1_login_camino_feliz(self):
        self.open_login()
        self.driver.find_element(By.ID, "username").send_keys("admin")
        self.driver.find_element(By.ID, "password").send_keys("admin123")
        self.driver.find_element(By.ID, "login-button").click()

        self.wait_for_id("create-task-form")
        self.assertIn("/dashboard", self.driver.current_url)
        self.assertIn("admin", self.driver.page_source)

    def test_us1_login_prueba_negativa(self):
        self.open_login()
        self.driver.find_element(By.ID, "username").send_keys("admin")
        self.driver.find_element(By.ID, "password").send_keys("clave-incorrecta")
        self.driver.find_element(By.ID, "login-button").click()

        self.wait_for_id("login-error")
        self.assertIn("incorrectos", self.driver.find_element(By.ID, "login-error").text)
        self.assertIn("/login", self.driver.current_url)
        self.assertTrue(self.driver.find_elements(By.ID, "login-form"))

    def test_us1_login_prueba_limites(self):
        self.open_login()
        self.driver.execute_script("document.getElementById('login-form').noValidate = true;")
        self.driver.find_element(By.ID, "login-button").click()

        self.wait_for_id("login-error")
        self.assertIn("incorrectos", self.driver.find_element(By.ID, "login-error").text)
        self.assertTrue(self.driver.find_elements(By.ID, "login-form"))

    def test_us2_crear_tarea_camino_feliz(self):
        self.login()
        self.create_task_ui("Informe mensual", "Entregar informe del mes", "high", "in_progress")

        task = list_tasks(self.db_path)[-1]
        self.assertEqual(task["title"], "Informe mensual")
        self.assertEqual(task["description"], "Entregar informe del mes")
        self.assertEqual(task["priority"], "high")
        self.assertEqual(task["status"], "in_progress")
        self.assertIn("Informe mensual", self.driver.find_element(By.ID, "tasks-body").text)

    def test_us2_crear_tarea_prueba_negativa(self):
        self.login()
        self.fill_create_form("   ", "Descripción sin título", "low", "pending")
        self.driver.find_element(By.ID, "create-task-button").click()

        self.wait_for_id("form-error")
        self.assertIn("obligatorio", self.driver.find_element(By.ID, "form-error").text)
        self.assertEqual(list_tasks(self.db_path), [])
        self.assertTrue(self.driver.find_elements(By.ID, "empty-tasks-row"))

    def test_us2_crear_tarea_prueba_limites(self):
        self.login()
        boundary_title = "A" * 100
        self.assertEqual(len(boundary_title), 100)
        self.create_task_ui(boundary_title)

        task = list_tasks(self.db_path)[-1]
        self.assertEqual(len(task["title"]), 100)
        self.assertIn(boundary_title, self.driver.find_element(By.ID, "tasks-body").text)

    def test_us3_listar_tareas_camino_feliz(self):
        self.login()
        self.create_task_ui("Tarea uno", "Primera tarea", "low", "pending")
        self.create_task_ui("Tarea dos", "Segunda tarea", "high", "done")

        tasks_body = self.driver.find_element(By.ID, "tasks-body").text
        self.assertIn("Tarea uno", tasks_body)
        self.assertIn("Tarea dos", tasks_body)
        self.assertEqual(len(list_tasks(self.db_path)), 2)

    def test_us3_listar_tareas_prueba_negativa(self):
        self.driver.get(self.url("/dashboard"))

        self.wait.until(lambda driver: "/login" in driver.current_url)
        self.wait_for_id("login-form")
        self.assertIn("/login", self.driver.current_url)

    def test_us3_listar_tareas_prueba_limites(self):
        self.login()

        self.wait_for_id("empty-tasks-row")
        self.assertIn("No hay tareas registradas", self.driver.find_element(By.ID, "empty-tasks-row").text)
        self.assertEqual(len(self.driver.find_elements(By.CSS_SELECTOR, "#tasks-body tr")), 1)

    def test_us4_actualizar_tarea_camino_feliz(self):
        self.login()
        task_id = self.create_task_ui("Tarea original", "Descripción original", "low", "pending")
        self.open_edit(task_id)

        self.fill_edit_form("Tarea actualizada", "Descripción actualizada", "high", "done")
        self.driver.find_element(By.ID, "save-task-button").click()

        self.wait.until(lambda driver: driver.current_url.endswith("/dashboard"))
        self.wait.until(
            lambda driver: "Tarea actualizada" in driver.execute_script("return document.body.innerText")
        )
        task = get_task(self.db_path, task_id)
        self.assertEqual(task["title"], "Tarea actualizada")
        self.assertEqual(task["description"], "Descripción actualizada")
        self.assertEqual(task["priority"], "high")
        self.assertEqual(task["status"], "done")
        self.assertNotIn("Tarea original", self.driver.page_source)

    def test_us4_actualizar_tarea_prueba_negativa(self):
        self.login()
        task_id = self.create_task_ui("Tarea válida", "No debe cambiar", "medium", "pending")
        self.open_edit(task_id)

        self.fill_edit_form("   ", "No debe cambiar", "medium", "pending")
        self.driver.find_element(By.ID, "save-task-button").click()

        self.wait_for_id("form-error")
        self.assertIn("obligatorio", self.driver.find_element(By.ID, "form-error").text)
        task = get_task(self.db_path, task_id)
        self.assertEqual(task["title"], "Tarea válida")
        self.assertEqual(task["description"], "No debe cambiar")

    def test_us4_actualizar_tarea_prueba_limites(self):
        self.login()
        task_id = self.create_task_ui("Título corto", priority="low", status="pending")
        self.open_edit(task_id)

        boundary_title = "B" * 100
        self.assertEqual(len(boundary_title), 100)
        self.fill_edit_form(boundary_title, "Descripción límite", "medium", "in_progress")
        self.driver.find_element(By.ID, "save-task-button").click()

        self.wait.until(lambda driver: driver.current_url.endswith("/dashboard"))
        task = get_task(self.db_path, task_id)
        self.assertEqual(task["title"], boundary_title)
        self.assertEqual(task["priority"], "medium")
        self.assertEqual(task["status"], "in_progress")

    def test_us5_eliminar_tarea_camino_feliz(self):
        self.login()
        first_id = self.create_task_ui("Tarea a eliminar", "Se eliminará", "low", "pending")
        self.create_task_ui("Tarea que permanece", "No se eliminará", "high", "done")

        self.delete_task_ui(first_id)

        tasks_body = self.driver.find_element(By.ID, "tasks-body").text
        self.assertNotIn("Tarea a eliminar", tasks_body)
        self.assertIn("Tarea que permanece", tasks_body)
        self.assertIsNone(get_task(self.db_path, first_id))
        self.assertEqual(len(list_tasks(self.db_path)), 1)

    def test_us5_eliminar_tarea_prueba_negativa(self):
        self.login()
        status = self.driver.execute_async_script(
            """
            const done = arguments[arguments.length - 1];
            fetch('/tasks/9999/delete', {method: 'POST', credentials: 'same-origin'})
                .then(response => done(response.status))
                .catch(() => done('fetch_error'));
            """
        )

        self.assertEqual(status, 404)
        self.assertTrue(self.driver.find_elements(By.ID, "create-task-form"))

    def test_us5_eliminar_tarea_prueba_limites(self):
        self.login()
        task_id = self.create_task_ui("Única tarea", "Se elimina y queda lista vacía", "medium", "pending")

        self.delete_task_ui(task_id)

        self.wait_for_id("empty-tasks-row")
        self.assertIn("No hay tareas registradas", self.driver.find_element(By.ID, "empty-tasks-row").text)
        self.assertEqual(list_tasks(self.db_path), [])


if __name__ == "__main__":
    unittest.main()
