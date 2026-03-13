# Generador de Citas Médicas

Aplicación web para gestionar citas médicas con autenticación de usuarios.

## Tecnologías usadas
- Python
- Flask
- MySQL
- HTML
- CSS
- REST API

## Funcionalidades
- Registro de usuarios
- Login con sesiones
- CRUD de citas (crear, leer, actualizar, eliminar)
- Panel de administración para gestión completa
- Validaciones estrictas para evitar datos incorrectos
- API REST para consumir citas desde aplicaciones externas

## Instalación y ejecución
1. Clonar el repositorio:
bash
git clone https://github.com/JordySerrato/Generador-de-Citas-M-dicas.git
cd medical-appointments
Instalar dependencias:
pip install -r requirements.txt
Configurar la base de datos MySQL:
Crear la base de datos citas
Crear las tablas usuarios y citas según tu script de creación
Ajustar usuario y contraseña en db.py si es necesario
Ejecutar la app:
python app.py
Abrir en el navegador: http://127.0.0.1:5000/

# API Endpoints
Método	Endpoint	Descripción
GET	/api/appointments	 Listar todas las citas
POST	/api/appointments	Crear nueva cita
PUT	/api/appointments/<id>	Actualizar cita existente
DELETE	/api/appointments/<id>	Eliminar cita existente

Ejemplo JSON para crear/editar cita
{
  "patient_name": "Juan Pérez",
  "age": 30,
  "gender": "Masculino",
  "phone": "987654321",
  "description": "Consulta general",
  "user_id": 1
}

# Screenshots


![Login](screenshots/login.png)
![Admin Dashboard](screenshots/admin_dashboard.png)
![User Dashboard](screenshots/user_dashboard.png)
![Appointments](screenshots/appointments.png)
![API Appointments](screenshots/api_appointments.png)

# Uso
Registrarse o iniciar sesión.
Crear, editar o eliminar citas desde la interfaz web (según rol).
Consumir la API REST desde Postman o cualquier cliente HTTP.

