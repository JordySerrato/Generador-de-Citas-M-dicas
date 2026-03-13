from flask import Flask, render_template, request, redirect, session, jsonify, flash
from db import get_db_connection
import re

app = Flask(__name__)
app.secret_key = "clave_secreta_123"

# =================== PÁGINA PRINCIPAL ===================
@app.route("/")
def index():
    return render_template("index.html")

# =================== REGISTRO ===================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not email or not password:
            flash("Todos los campos son obligatorios")
            return redirect("/register")
        if len(password) < 6:
            flash("La contraseña debe tener al menos 6 caracteres")
            return redirect("/register")
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash("Correo electrónico inválido")
            return redirect("/register")

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM usuarios WHERE email=%s", (email,))
            if cursor.fetchone():
                flash("Este correo ya está registrado")
                cursor.close()
                conn.close()
                return redirect("/register")

            cursor.execute(
                "INSERT INTO usuarios (nombre, email, password, role) VALUES (%s,%s,%s,'user')",
                (username, email, password)
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Usuario registrado correctamente")
            return redirect("/login")
        except Exception as e:
            return f"Error al registrar usuario: {e}"

    return render_template("register.html")

# =================== LOGIN ===================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        if not email or not password:
            flash("Debes completar todos los campos")
            return redirect("/login")

        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM usuarios WHERE email=%s AND password=%s",
                (email, password)
            )
            user = cursor.fetchone()
            cursor.close()
            conn.close()

            if user:
                session["user_id"] = user[0]
                session["role"] = user[4]
                return redirect("/dashboard")
            else:
                flash("Usuario o contraseña incorrectos")
                return redirect("/login")
        except Exception as e:
            return f"Error en login: {e}"

    return render_template("login.html")

# =================== DASHBOARD ===================
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")
    if session.get("role") == "admin":
        return render_template("admin_dashboard.html")
    else:
        return render_template("user_dashboard.html")

# =================== VER CITAS ===================
@app.route("/appointments")
def appointments():
    if "user_id" not in session:
        return redirect("/login")
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM citas")
        citas = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template("appointments.html", appointments=citas)
    except Exception as e:
        return f"Error al obtener citas: {e}"

# =================== CREAR CITA ===================
@app.route("/add_appointment", methods=["GET","POST"])
def add_appointment():
    if "user_id" not in session:
        return redirect("/login")
    if request.method == "POST":
        # === VALIDACIONES ===
        patient_name = request.form.get("title", "").strip()
        age = request.form.get("age", "").strip()
        gender = request.form.get("gender", "").strip()
        phone = request.form.get("phone", "").strip()
        description = request.form.get("description", "").strip()

        # Nombre
        if not patient_name:
            flash("El nombre del paciente es obligatorio")
            return redirect("/add_appointment")
        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]+$", patient_name):
            flash("El nombre solo puede contener letras")
            return redirect("/add_appointment")
        if len(patient_name) > 100:
            flash("Nombre demasiado largo")
            return redirect("/add_appointment")
        patient_name = patient_name.title()

        # Edad
        if not age:
            flash("La edad es obligatoria")
            return redirect("/add_appointment")
        if not age.isdigit():
            flash("La edad debe ser numérica")
            return redirect("/add_appointment")
        age = int(age)
        if age < 0 or age > 120:
            flash("Edad inválida")
            return redirect("/add_appointment")

        # Género
        if gender not in ["Masculino", "Femenino", "Otro"]:
            flash("Seleccione un género válido")
            return redirect("/add_appointment")

        # Teléfono
        if not phone:
            flash("El teléfono es obligatorio")
            return redirect("/add_appointment")
        if not phone.isdigit() or len(phone) != 9:
            flash("El teléfono debe tener 9 números")
            return redirect("/add_appointment")

        # Descripción
        if not description:
            flash("La descripción es obligatoria")
            return redirect("/add_appointment")
        if len(description) > 255:
            flash("Descripción demasiado larga")
            return redirect("/add_appointment")

        user_id = session["user_id"]

        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO citas (patient_name, age, gender, phone, description, user_id) VALUES (%s,%s,%s,%s,%s,%s)",
                (patient_name, age, gender, phone, description, user_id)
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Cita creada correctamente")
            return redirect("/appointments")
        except Exception as e:
            return f"Error al agregar cita: {e}"

    return render_template("create_appointment.html")

# =================== EDITAR CITA (SOLO ADMIN) ===================
@app.route("/edit_appointment/<int:id>", methods=["GET","POST"])
def edit_appointment(id):
    if "user_id" not in session:
        return redirect("/login")
    if session.get("role") != "admin":
        return "No tienes permisos para editar citas"

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        patient_name = request.form.get("title", "").strip()
        age = request.form.get("age", "").strip()
        gender = request.form.get("gender", "").strip()
        phone = request.form.get("phone", "").strip()
        description = request.form.get("description", "").strip()

        # ==== VALIDACIONES IGUAL QUE CREAR ====
        if not patient_name or not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]+$", patient_name) or len(patient_name) > 100:
            flash("Nombre inválido")
            return redirect(f"/edit_appointment/{id}")
        patient_name = patient_name.title()

        if not age or not age.isdigit() or int(age) < 0 or int(age) > 120:
            flash("Edad inválida")
            return redirect(f"/edit_appointment/{id}")
        age = int(age)

        if gender not in ["Masculino", "Femenino", "Otro"]:
            flash("Género inválido")
            return redirect(f"/edit_appointment/{id}")

        if not phone or not phone.isdigit() or len(phone) != 9:
            flash("Teléfono inválido")
            return redirect(f"/edit_appointment/{id}")

        if not description or len(description) > 255:
            flash("Descripción inválida")
            return redirect(f"/edit_appointment/{id}")

        try:
            cursor.execute(
                "UPDATE citas SET patient_name=%s, age=%s, gender=%s, phone=%s, description=%s WHERE id=%s",
                (patient_name, age, gender, phone, description, id)
            )
            conn.commit()
            flash("Cita actualizada correctamente")
            return redirect("/appointments")
        except Exception as e:
            return f"Error al actualizar cita: {e}"
        finally:
            cursor.close()
            conn.close()

    # Obtener datos de la cita para el formulario
    cursor.execute("SELECT * FROM citas WHERE id=%s", (id,))
    cita = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template("edit_appointment.html", appointment=cita)

# =================== ELIMINAR CITA (SOLO ADMIN) ===================
@app.route("/delete_appointment/<int:id>")
def delete_appointment(id):
    if "user_id" not in session:
        return redirect("/login")
    if session.get("role") != "admin":
        return "No tienes permisos para eliminar citas"
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM citas WHERE id=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
        flash("Cita eliminada correctamente")
        return redirect("/appointments")
    except Exception as e:
        return f"Error al eliminar cita: {e}"

# =================== LOGOUT ===================
@app.route("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("role", None)
    return redirect("/login")

# =================== API REST ===================
@app.route("/api/appointments", methods=["GET"])
def api_get_appointments():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM citas")
    citas = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(citas)

@app.route("/api/appointments/<int:id>", methods=["DELETE"])
def api_delete_appointment(id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM citas WHERE id=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Cita eliminada correctamente"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =================== API REST: CREAR CITA ===================
@app.route("/api/appointments", methods=["POST"])
def api_create_appointment():
    try:
        data = request.get_json()
        patient_name = data.get("patient_name", "").strip()
        age = data.get("age")
        gender = data.get("gender", "").strip()
        phone = data.get("phone", "").strip()
        description = data.get("description", "").strip()
        user_id = data.get("user_id", 1)  # Por defecto 1 para pruebas

        # Validaciones básicas (igual que en la app web)
        if not patient_name or not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]+$", patient_name) or len(patient_name) > 100:
            return jsonify({"error": "Nombre inválido"}), 400
        if not isinstance(age, int) or age < 0 or age > 120:
            return jsonify({"error": "Edad inválida"}), 400
        if gender not in ["Masculino", "Femenino", "Otro"]:
            return jsonify({"error": "Género inválido"}), 400
        if not phone or not phone.isdigit() or len(phone) != 9:
            return jsonify({"error": "Teléfono inválido"}), 400
        if not description or len(description) > 255:
            return jsonify({"error": "Descripción inválida"}), 400

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO citas (patient_name, age, gender, phone, description, user_id) VALUES (%s,%s,%s,%s,%s,%s)",
            (patient_name, age, gender, phone, description, user_id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Cita creada correctamente"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =================== API REST: ACTUALIZAR CITA ===================
@app.route("/api/appointments/<int:id>", methods=["PUT"])
def api_update_appointment(id):
    try:
        data = request.get_json()
        patient_name = data.get("patient_name", "").strip()
        age = data.get("age")
        gender = data.get("gender", "").strip()
        phone = data.get("phone", "").strip()
        description = data.get("description", "").strip()

        # Validaciones
        if not patient_name or not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]+$", patient_name) or len(patient_name) > 100:
            return jsonify({"error": "Nombre inválido"}), 400
        if not isinstance(age, int) or age < 0 or age > 120:
            return jsonify({"error": "Edad inválida"}), 400
        if gender not in ["Masculino", "Femenino", "Otro"]:
            return jsonify({"error": "Género inválido"}), 400
        if not phone or not phone.isdigit() or len(phone) != 9:
            return jsonify({"error": "Teléfono inválido"}), 400
        if not description or len(description) > 255:
            return jsonify({"error": "Descripción inválida"}), 400

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE citas SET patient_name=%s, age=%s, gender=%s, phone=%s, description=%s WHERE id=%s",
            (patient_name, age, gender, phone, description, id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Cita actualizada correctamente"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
# =================== INICIAR SERVIDOR ===================
if __name__ == "__main__":
    app.run(debug=True)