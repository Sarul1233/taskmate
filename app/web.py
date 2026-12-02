
import json
import os
import hmac
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("TASKMATE_SECRET_KEY")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "tasks.json"


# =========================
# A. OOP: Encapsulation
# =========================
class Task:
    def __init__(self, nama, selesai=False):
        self._nama = nama
        self._selesai = bool(selesai)

    @property
    def nama(self):
        return self._nama

    @nama.setter
    def nama(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Nama tugas tidak boleh kosong.")
        self._nama = value.strip()

    @property
    def selesai(self):
        return self._selesai

    @selesai.setter
    def selesai(self, value):
        if not isinstance(value, bool):
            raise ValueError("Status selesai harus berupa boolean.")
        self._selesai = value

    def toggle(self):
        self._selesai = not self._selesai

    def to_dict(self):
        return {
            "nama": self.nama,
            "selesai": self.selesai,
        }


# =========================
# B. OOP: Inheritance
# =========================
class PriorityTask(Task):
    def __init__(self, nama, selesai=False, prioritas="normal"):
        super().__init__(nama, selesai)
        self.prioritas = prioritas

    def to_dict(self):
        data = super().to_dict()
        data["prioritas"] = self.prioritas
        return data


def make_task(data):
    """Membuat object Task dari data JSON."""
    if isinstance(data, str):
        return Task(data)

    if not isinstance(data, dict):
        raise ValueError("Format tugas tidak valid.")

    nama = data.get("nama", data.get("name", ""))
    selesai = data.get("selesai", False)

    if not isinstance(nama, str) or not nama.strip():
        raise ValueError("Nama tugas tidak boleh kosong.")

    if not isinstance(selesai, bool):
        raise ValueError("Status selesai harus true atau false.")

    if "prioritas" in data:
        prioritas = data["prioritas"]
        if prioritas not in ("rendah", "normal", "tinggi"):
            raise ValueError(
                "Prioritas harus rendah, normal, atau tinggi."
            )
        return PriorityTask(nama, selesai, prioritas)

    return Task(nama, selesai)


# =========================
# C. Penyimpanan JSON
# =========================
def load_tasks():
    if not DATA_FILE.exists():
        return []

    with DATA_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Isi tasks.json harus berupa list.")

    return [make_task(item).to_dict() for item in data]


def save_tasks(tasks):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    temp_file = DATA_FILE.with_suffix(".tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(tasks, file, ensure_ascii=False, indent=2)

    temp_file.replace(DATA_FILE)


def find_task_index(tasks, task_id):
    if task_id < 0 or task_id >= len(tasks):
        return None
    return task_id


def api_error(message, status_code):
    return jsonify({"error": message}), status_code


# =========================
# Login dan proteksi akses
# =========================
@app.before_request
def require_login():
    if request.endpoint in ("login", "static") or request.endpoint is None:
        return None

    if session.get("logged_in"):
        return None

    if request.path.startswith("/api/"):
        return jsonify({"error": "Login diperlukan."}), 401

    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("logged_in"):
        return redirect(url_for("index"))

    error = None

    if request.method == "POST":
        expected_user = os.environ.get("TASKMATE_ADMIN_USER", "")
        expected_password = os.environ.get("TASKMATE_ADMIN_PASSWORD", "")
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if not expected_user or not expected_password:
            error = "Konfigurasi akun admin belum diatur."
        elif (
            hmac.compare_digest(username, expected_user)
            and hmac.compare_digest(password, expected_password)
        ):
            if not app.config.get("SECRET_KEY"):
                error = "Secret key server belum dikonfigurasi."
            else:
                session.clear()
                session["logged_in"] = True
                session["username"] = expected_user
                return redirect(url_for("index"))
        else:
            error = "Username atau password salah."

    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


# =========================
# D. Dashboard Web
# =========================
@app.route("/")
def index():
    try:
        tasks = load_tasks()
    except (OSError, json.JSONDecodeError, ValueError):
        app.logger.exception("Gagal membaca data tugas.")
        return "Data tugas tidak dapat dibaca.", 500

    total = len(tasks)
    completed = sum(1 for task in tasks if task["selesai"])
    pending = total - completed
    progress = round(completed / total * 100) if total else 0

    return render_template(
        "index.html",
        tasks=tasks,
        total=total,
        completed=completed,
        pending=pending,
        progress=progress,
    )


@app.route("/add", methods=["POST"])
def add_task():
    nama = request.form.get("nama", request.form.get("task", "")).strip()

    if not nama:
        return "Nama tugas tidak boleh kosong.", 400

    try:
        tasks = load_tasks()
        tasks.append(Task(nama).to_dict())
        save_tasks(tasks)
    except (OSError, json.JSONDecodeError, ValueError):
        app.logger.exception("Gagal menambahkan tugas.")
        return "Tugas gagal disimpan.", 500

    return redirect(url_for("index"))


@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id):
    try:
        tasks = load_tasks()
        index = find_task_index(tasks, task_id)

        if index is None:
            return "Tugas tidak ditemukan.", 404

        task = make_task(tasks[index])
        task.toggle()
        tasks[index] = task.to_dict()
        save_tasks(tasks)
    except (OSError, json.JSONDecodeError, ValueError):
        app.logger.exception("Gagal mengubah status tugas.")
        return "Status tugas gagal diubah.", 500

    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    try:
        tasks = load_tasks()
        index = find_task_index(tasks, task_id)

        if index is None:
            return "Tugas tidak ditemukan.", 404

        tasks.pop(index)
        save_tasks(tasks)
    except (OSError, json.JSONDecodeError, ValueError):
        app.logger.exception("Gagal menghapus tugas.")
        return "Tugas gagal dihapus.", 500

    return redirect(url_for("index"))


# =========================
# E. REST API: JSON
# =========================
@app.route("/api/tasks", methods=["GET"])
def api_get_tasks():
    try:
        tasks = load_tasks()
        result = [
            {"id": index, **task}
            for index, task in enumerate(tasks)
        ]
        return jsonify({"tasks": result, "total": len(result)}), 200
    except (OSError, json.JSONDecodeError, ValueError):
        app.logger.exception("API gagal membaca tugas.")
        return api_error("Data tugas gagal dibaca.", 500)


@app.route("/api/tasks", methods=["POST"])
def api_create_task():
    if not request.is_json:
        return api_error("Kirim data dengan Content-Type: application/json.", 400)

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return api_error("Body JSON harus berupa object.", 400)

    try:
        task = make_task(data)
        tasks = load_tasks()
        tasks.append(task.to_dict())
        save_tasks(tasks)

        return jsonify({
            "message": "Tugas berhasil ditambahkan.",
            "id": len(tasks) - 1,
            "task": task.to_dict(),
        }), 201
    except ValueError as error:
        return api_error(str(error), 400)
    except (OSError, json.JSONDecodeError):
        app.logger.exception("API gagal menambahkan tugas.")
        return api_error("Tugas gagal disimpan.", 500)


@app.route("/api/tasks/<int:task_id>", methods=["PUT", "PATCH"])
def api_update_task(task_id):
    if not request.is_json:
        return api_error("Kirim data dengan Content-Type: application/json.", 400)

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return api_error("Body JSON harus berupa object.", 400)

    try:
        tasks = load_tasks()
        index = find_task_index(tasks, task_id)

        if index is None:
            return api_error("Tugas tidak ditemukan.", 404)

        current = tasks[index]
        updated = dict(current)

        if "nama" in data or "name" in data:
            updated["nama"] = data.get("nama", data.get("name"))

        if "selesai" in data:
            updated["selesai"] = data["selesai"]

        if "prioritas" in data:
            updated["prioritas"] = data["prioritas"]

        task = make_task(updated)
        tasks[index] = task.to_dict()
        save_tasks(tasks)

        return jsonify({
            "message": "Tugas berhasil diperbarui.",
            "id": task_id,
            "task": task.to_dict(),
        }), 200
    except ValueError as error:
        return api_error(str(error), 400)
    except (OSError, json.JSONDecodeError):
        app.logger.exception("API gagal memperbarui tugas.")
        return api_error("Tugas gagal diperbarui.", 500)


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def api_delete_task(task_id):
    try:
        tasks = load_tasks()
        index = find_task_index(tasks, task_id)

        if index is None:
            return api_error("Tugas tidak ditemukan.", 404)

        deleted = tasks.pop(index)
        save_tasks(tasks)

        return jsonify({
            "message": "Tugas berhasil dihapus.",
            "task": deleted,
        }), 200
    except (OSError, json.JSONDecodeError, ValueError):
        app.logger.exception("API gagal menghapus tugas.")
        return api_error("Tugas gagal dihapus.", 500)


# REST API: melihat semua tugas

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
