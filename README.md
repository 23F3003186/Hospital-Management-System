# Health Care — Hospital Management System (HMS)

A full-stack Hospital Management System built with a **Flask / Flask-RESTful** backend and a **Vue 3 / Vite** single-page frontend. The platform supports role-based workflows for **Admins**, **Doctors**, and **Patients**, including department and doctor management, 7-day availability scheduling, appointment booking and lifecycle management, clinical treatment records, asynchronous CSV exports, and scheduled email/chat notifications powered by **Redis** and **Celery**.

---

## Project Overview

The repository is organized into two main applications:

```text
Hospital-Management-System/
├── backend/
│   ├── app.py                     # Flask app factory, Celery setup, periodic schedules, admin seed
│   ├── celery_config.py           # Celery broker/result backend (Redis) configuration
│   ├── requirements.txt           # Python dependencies
│   ├── templates/
│   │   └── mail_details.html      # HTML template for monthly doctor treatment reports
│   ├── instance/
│   │   └── hospital_db.sqlite3    # SQLite database file
│   └── application/
│       ├── cache.py               # Flask-Caching instance
│       ├── celery_init.py         # Flask-aware Celery task initialization
│       ├── config.py              # App & SMTP configuration
│       ├── database.py            # SQLAlchemy db instance
│       ├── mail.py                # SMTP email sender utility
│       ├── models.py              # SQLAlchemy models (User, Department, Doctor, Patient, Appointment, Treatment, Availability)
│       ├── resources.py           # Flask-RESTful API resources and role_required decorator
│       ├── routes.py              # API resource registration and CSV export Flask routes
│       ├── security.py            # Flask-JWT-Extended identity & user lookup loaders
│       ├── task.py                # Celery shared tasks (CSV export, monthly report, reminders)
│       └── utils.py               # Jinja2 HTML template renderer
└── frontend/
    ├── index.html                 # App entry HTML
    ├── package-lock.json          # Locked frontend dependencies (Vue 3, Vue Router, Axios, Vite)
    ├── vite.config.js             # Vite configuration with @vitejs/plugin-vue
    └── src/
        ├── App.vue                # Root router view
        ├── main.js                # Vue app bootstrap
        ├── routes.js              # Vue Router routes
        ├── style.css              # Global styles
        ├── assets/                # Static assets
        └── components/            # Role dashboards, auth views, availability, history & treatment forms
```

### Tech Stack

- **Backend:** Python, Flask 3.1, Flask-RESTful, Flask-SQLAlchemy (SQLite), Flask-JWT-Extended, Flask-Caching, Flask-CORS, Jinja2
- **Async & Scheduling:** Celery 5.6, Redis 6.4
- **Frontend:** Vue 3 (`^3.5.24`), Vue Router 4 (`^4.6.3`), Axios (`^1.13.2`), Vite 7 (`^7.2.4`)

---

## Features

### Authentication & Role-Based Access Control (RBAC)
- JWT-based authentication (`POST /login`) using `Flask-JWT-Extended` and password hashing via `werkzeug.security`.
- Supports three user roles: `admin`, `doctor`, and `patient`.
- Enforces role authorization via the `role_required` decorator and blocks blacklisted doctors and patients from logging in.

### Admin Capabilities
- **Admin Dashboard:** View aggregate counts (`doctor_count`, `patient_count`, `appointment_count`) and tables of registered doctors, registered patients, and active appointments.
- **Doctor Management:** Create, view, update, and deactivate (blacklist) doctors; automatically creates new departments on demand when assigning a doctor to a new department name.
- **Patient & Blacklist Management:** Update or deactivate patient records and toggle `blacklisted` status for either doctors or patients.
- **User Search:** Case-insensitive search across doctor and patient names (`GET /search?name=...`).

### Doctor Capabilities
- **Doctor Dashboard:** View upcoming appointments for the next 7 days and a filtered list of today's assigned patients.
- **Availability Scheduling:** Toggle availability across the next 7 days for morning (`08:00 - 12:00 AM`) and evening (`04:00 - 09:00 PM`) slots.
- **Appointment Management:** Mark appointments as completed or cancel active appointments.
- **Treatment Records:** Create, retrieve, and update clinical treatment details per appointment (`visit_type`, `test_done`, `diagnosis`, `prescription`, `medicines`).

### Patient Capabilities
- **Registration & Profile:** Self-register as a patient and view or edit profile details (`fullname`, `email`, `age`, `gender`, `contact`, `address`).
- **Department & Doctor Discovery:** Browse hospital departments, inspect doctors in each department, and view individual doctor profiles.
- **Appointment Booking & History:** Inspect a doctor's 7-day available slots, book an appointment, cancel upcoming appointments, and review past appointment history.
- **Treatment History & CSV Export:** View treatment history with a specific doctor and export records asynchronously as a downloadable CSV report.

### Caching & Background Jobs
- **API Caching:** `Flask-Caching` caches read-heavy `GET` endpoints for 60 seconds (`timeout=60`).
- **Async CSV Report (`download_csv_report`):** Generates treatment history CSV files in `backend/static/` via Celery and serves them for download once complete.
- **Monthly Doctor Reports (`monthly_report`):** Scheduled Celery task that renders `backend/templates/mail_details.html` and emails each doctor a summary of completed treatments from the past 30 days via SMTP.
- **Appointment Reminders (`appointment_reminder`):** Scheduled Celery task that sends Google Chat webhook reminders for appointments occurring on the current date.

---

## Installation Steps

### Prerequisites

- **Python 3.10+** (or compatible Python 3 environment)
- **Node.js & npm**
- **Redis** running locally on `localhost:6379` (used by Celery broker `db 0` and result backend `db 1`)

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Hospital-Management-System
```

### 2. Backend Setup

1. Navigate to the backend directory and create/activate a virtual environment:

   ```bash
   cd backend
   python -m venv venv
   ```

   - **Windows (PowerShell):**
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     source venv/bin/activate
     ```

2. Install Python dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Ensure the `static` directory exists inside `backend/` (required when exporting CSV treatment reports):

   ```bash
   mkdir static
   ```

4. Review configuration files before running:
   - `backend/application/config.py`: Configures `SQLALCHEMY_DATABASE_URI` (`sqlite:///hospital_db.sqlite3`), `JWT_SECRET_KEY`, and SMTP mail credentials (`SMTP_SERVER`, `SMTP_PORT`, `EMAIL_USER`, `EMAIL_PASSWORD`).
   - `backend/celery_config.py`: Configures Redis URLs (`redis://localhost:6379/0` and `redis://localhost:6379/1`) and `Timezone`.
   - `backend/application/task.py`: Contains the Google Chat webhook URL used by `appointment_reminder`.

   > **Security Note:** Update `JWT_SECRET_KEY`, SMTP credentials, and webhook URLs with your own secrets (and avoid committing live credentials) before deploying beyond local development.

5. Start the Flask API server:

   ```bash
   python app.py
   ```

   On startup (`__main__`), Flask initializes database tables (`db.create_all()`), seeds a default admin user if none exists (`navanit@gmail.com` / `navanit8`), and listens on `http://127.0.0.1:5000`.

6. Start Redis and Celery workers (in separate terminals from `backend/`):

   ```bash
   # Ensure Redis is running on localhost:6379
   redis-server

   # Terminal 1: Celery worker
   celery -A app.celery worker --loglevel=info

   # Terminal 2: Celery beat (for periodic monthly_report and appointment_reminder tasks)
   celery -A app.celery beat --loglevel=info
   ```

   > Note: On Windows, Celery workers often require `--pool=solo` (e.g., `celery -A app.celery worker --loglevel=info --pool=solo`).

### 3. Frontend Setup

1. Navigate to the frontend directory:

   ```bash
   cd frontend
   ```

2. Install dependencies and start the Vite development server:

   > **Note:** This repository currently includes `frontend/package-lock.json` (specifying `vue@^3.5.24`, `vue-router@^4.6.3`, `axios@^1.13.2`, `vite@^7.2.4`, and `@vitejs/plugin-vue@^6.0.1`), while `frontend/package.json` is not present in the root of `frontend/`. Ensure a valid `package.json` is created or restored before running `npm install`:

   ```json
   {
     "name": "frontend",
     "private": true,
     "version": "0.0.0",
     "type": "module",
     "scripts": {
       "dev": "vite",
       "build": "vite build",
       "preview": "vite preview"
     },
     "dependencies": {
       "axios": "^1.13.2",
       "vue": "^3.5.24",
       "vue-router": "^4.6.3"
     },
     "devDependencies": {
       "@vitejs/plugin-vue": "^6.0.1",
       "vite": "^7.2.4"
     }
   }
   ```

   Then run:

   ```bash
   npm install
   npm run dev
   ```

   The Vite app runs by default at `http://localhost:5173` (or `http://127.0.0.1:5173`) and sends API requests to `http://127.0.0.1:5000`.

---

## API Documentation

- **Base URL:** `http://127.0.0.1:5000`
- **Authentication:** Protected endpoints expect a JWT Bearer token in the `Authorization` header:
  ```http
  Authorization: Bearer <token>
  ```
- **Role Restrictions:** Endpoints marked with `admin`, `doctor`, or `patient` enforce `current_user.role` via `@role_required(...)` and return `403` if the caller's role does not match.

### 1. Authentication & Patient Registration

#### `POST /login`
Authenticates an admin, doctor, or patient and returns a JWT access token.
- **Access:** Public
- **Request Body (JSON):**
  ```json
  {
    "email": "user@example.com",
    "password": "secret"
  }
  ```
- **Responses:**
  - `200 OK`:
    ```json
    {
      "message": "Login successful",
      "token": "<jwt_token>",
      "role": "patient"
    }
    ```
  - `400 Bad Request`: Invalid email, invalid password, or `"You are blacklisted"`.

#### `POST /register/patient`
Registers a new patient account (`User` + `Patient`).
- **Access:** Public
- **Request Body (JSON):**
  - Required: `fullname` (string), `email` (string), `password` (string)
  - Optional: `age` (int), `gender` (string), `contact` (string), `address` (string)
- **Responses:**
  - `201 Created`: `{"message": "Patient registered successfully!"}`
  - `400 Bad Request`: `{"message": "User with this email already exists"}`

#### `GET /register/patient`
Fetches a patient profile by `Patient.id`.
- **Access:** Authenticated (`@jwt_required`)
- **Query Parameters:** `id` (required, integer `Patient.id`)
- **Responses:**
  - `200 OK`:
    ```json
    {
      "patient": {
        "user_id": 2,
        "patient_id": 1,
        "fullname": "Jane Doe",
        "email": "jane@example.com",
        "age": 29,
        "gender": "Female",
        "contact": "9876543210",
        "address": "123 Main St"
      }
    }
    ```
  - `400 Bad Request` / `404 Not Found`

#### `PUT /register/patient`
Updates a patient's user and profile fields.
- **Access:** Authenticated (`@jwt_required`)
- **Request Body (JSON):**
  - Required: `id` (integer `Patient.id`)
  - Optional: `fullname`, `email`, `age`, `gender`, `contact`, `address`
- **Responses:**
  - `200 OK`: `{"message": "Patient details updated successfully!"}`
  - `404 Not Found`: `{"message": "User not found"}`

#### `DELETE /register/patient`
Soft-deactivates (blacklists) a patient by `User.id`.
- **Access:** `admin`
- **Query Parameters:** `id` (integer `User.id`)
- **Responses:** `200 OK` / `404 Not Found`

---

### 2. Admin & User Management

#### `GET /admin_dashboard`
Returns summary counts and lists of doctors, patients, and active appointments (`status == True`). Cached for 60 seconds.
- **Access:** `admin`
- **Responses:**
  - `200 OK`:
    ```json
    {
      "fullname": "Navanit",
      "doctor_count": 3,
      "patient_count": 5,
      "appointment_count": 4,
      "doctors": [
        {
          "doc_id": 1,
          "user_id": 2,
          "name": "Dr. Smith",
          "email": "smith@example.com",
          "department": "Cardiology",
          "experience": 10,
          "blacklisted": false,
          "role": "doctor"
        }
      ],
      "patients": [
        {
          "patient_id": 1,
          "user_id": 3,
          "name": "Jane Doe",
          "email": "jane@example.com",
          "address": "123 Main St",
          "blacklisted": false,
          "role": "patient"
        }
      ],
      "appointments": [
        {
          "id": 1,
          "patient_id": 1,
          "doctor_id": 1,
          "patient": "Jane Doe",
          "doctor": "Dr. Smith",
          "department": "Cardiology",
          "date": "29-11-2026"
        }
      ]
    }
    ```

#### `GET /search`
Searches doctors and patients by full name (case-insensitive substring match). Cached for 60 seconds.
- **Access:** `admin`
- **Query Parameters:** `name` (required, non-empty string)
- **Responses:**
  - `200 OK`: `{"doctors": [...], "patients": [...]}`
  - `400 Bad Request`: `{"message": "Query cannot be empty"}`

#### `PUT /blacklist_user`
Toggles the `blacklisted` boolean flag for a doctor or patient.
- **Access:** `admin`
- **Query Parameters:**
  - `id` (required, integer `User.id`)
  - `role` (required, `"doctor"` or `"patient"`)
- **Responses:**
  - `200 OK`: `{"message": "Doctor blacklist status updated"}` or `{"message": "Patient blacklist status updated"}`
  - `400 Bad Request` / `404 Not Found`

---

### 3. Doctors & Departments

#### `POST /doctor/details`
Creates a new doctor (`User` with role `"doctor"` + `Doctor`), creating the `Department` record if it does not yet exist.
- **Access:** `admin`
- **Request Body (JSON):**
  - Required: `fullname`, `email`, `password`, `department`
  - Optional: `dpt_desc`, `specialization`, `phone`, `experience` (int), `about`
- **Responses:**
  - `201 Created`: `{"message": "Doctor created successfully!"}`
  - `400 Bad Request`: `{"message": "Doctor with this email already exists"}`

#### `GET /doctor/details`
Fetches details for a single doctor by `Doctor.id`. Cached for 60 seconds.
- **Access:** Authenticated (`@jwt_required`)
- **Query Parameters:** `id` (required, integer `Doctor.id`)
- **Responses:**
  - `200 OK`:
    ```json
    {
      "doctor": {
        "doc_id": 1,
        "user_id": 2,
        "fullname": "Dr. Smith",
        "email": "smith@example.com",
        "department": "Cardiology",
        "dpt_desc": "Heart care",
        "specialization": "Interventional Cardiology",
        "phone": "555-0100",
        "experience": 10,
        "about": "Senior cardiologist"
      }
    }
    ```

#### `PUT /doctor/details`
Updates an existing doctor's profile and department assignment.
- **Access:** `admin`
- **Request Body (JSON):**
  - Required: `id` (integer `Doctor.id`)
  - Optional: `fullname`, `email`, `department`, `dpt_desc`, `specialization`, `phone`, `experience` (int), `about`
- **Responses:**
  - `200 OK`: `{"message": "Doctor updated successfully!"}`
  - `400 Bad Request` (email already in use) / `404 Not Found`

#### `DELETE /doctor/details`
Soft-deactivates (blacklists) a doctor by `User.id`.
- **Access:** `admin`
- **Query Parameters:** `id` (integer `User.id`)
- **Responses:** `200 OK`: `{"message": "Doctor deactivated successfully"}` / `404 Not Found`

#### `GET /department/details`
Lists all departments, or fetches a specific department and its doctors when `department_name` is supplied. Cached for 60 seconds.
- **Access:** Authenticated (`@jwt_required`)
- **Query Parameters:** `department_name` (optional string)
- **Responses:**
  - Without `department_name` (`200 OK`): `{"departments": [{"id": 1, "name": "Cardiology", "description": "..."}]}`
  - With `department_name` (`200 OK`): `{"name": "Cardiology", "description": "...", "doctors": [...]}`
  - `404 Not Found` if `department_name` does not match any department.

#### `POST /department/details`
Creates a new department.
- **Access:** `admin`
- **Request Body (JSON):** `name` (required), `description` (required)
- **Responses:** `201 Created`

---

### 4. Doctor Availability

#### `GET /doctor/availability`
Retrieves a doctor's configured availability slots. Cached for 60 seconds.
- **Access:** Authenticated (`@jwt_required`)
- **Query Parameters:** `doctor_UserId` (required, integer `User.id` of the doctor)
- **Responses:**
  - `200 OK`:
    ```json
    {
      "user_id": 3,
      "availability": [
        { "date": "2026-11-30", "time": "08:00 - 12:00 AM" }
      ]
    }
    ```

#### `POST /doctor/availability`
Adds or removes availability slots for a doctor.
- **Access:** `doctor`
- **Query Parameters:** `doctor_UserId` (required, integer `User.id` of the doctor)
- **Request Body (JSON array):**
  ```json
  [
    { "date": "2026-11-30", "time": "08:00 - 12:00 AM", "hasRemove": false },
    { "date": "2026-12-01", "time": "04:00 - 09:00 PM", "hasRemove": true }
  ]
  ```
- **Responses:** `200 OK`: `{"message": "Availability updated"}` / `400 Bad Request`

---

### 5. Appointments

#### `POST /appointment/details`
Books an appointment for a patient with a doctor. If the patient already has an active appointment with that doctor within the next 7 days at a different slot, the previous one is replaced; booking the exact same date and time returns `400`.
- **Access:** `patient`
- **Request Body (JSON):**
  - Required: `patient_UserId` (int), `doctor_UserId` (int), `date` (`YYYY-MM-DD`), `time` (string), `status` (boolean)
- **Responses:**
  - `201 Created`: `{"message": "Appointment created successfully!"}`
  - `400 Bad Request`: Invalid date format or `"Appointment already booked"`

#### `GET /appointment/details`
Fetches appointments scoped to the authenticated user's role (`doctor` and `patient` return active appointments within the next 7 days; `admin` returns all active non-blacklisted appointments). Cached for 60 seconds.
- **Access:** Authenticated (`@jwt_required`)
- **Responses:**
  - `200 OK`:
    ```json
    {
      "user_id": 3,
      "user_role_id": 1,
      "fullname": "Jane Doe",
      "appointments": [
        {
          "id": 1,
          "patient_id": 1,
          "patient_UserId": 3,
          "patient_name": "Jane Doe",
          "patient_age": 29,
          "patient_gender": "Female",
          "doctor_name": "Dr. Smith",
          "doctor_id": 1,
          "doctor_UserId": 2,
          "department": "Cardiology",
          "date": "30-11-2026",
          "time": "08:00 - 12:00 AM",
          "status": true,
          "mark_completed": false
        }
      ]
    }
    ```

#### `PUT /appointment/details`
Updates appointment status (`status`: cancel/rebook) or completion (`marked`: doctor only). Rejects updates if `mark_completed` is already `True`.
- **Access:** Authenticated (`@jwt_required`)
- **Query Parameters:** `role` (`"doctor"` or `"patient"`), `appointment_id` (int)
- **Request Body (JSON):** `status` (optional boolean), `marked` (optional boolean, used when `role=doctor`)
- **Responses:** `200 OK`: `{"message": "Appointment updated"}` / `400 Bad Request`

#### `GET /patient/appointment`
Fetches summary details for a single appointment by ID. Cached for 60 seconds.
- **Access:** Authenticated (`@jwt_required`)
- **Query Parameters:** `id` (required, integer `Appointment.id`)
- **Responses:** `200 OK`: `{"appointment": {...}}` / `400` / `404`

#### `GET /appointment/history`
Lists active appointments (`status == True`) for a patient by `User.id`. Cached for 60 seconds.
- **Access:** Authenticated (`@jwt_required`)
- **Query Parameters:** `id` (required, integer `User.id` of the patient)
- **Responses:** `200 OK`: `{"patient_name": "...", "appointments": [...]}`

---

### 6. Treatments & CSV Export

#### `GET /treatment`
Retrieves treatment details for an appointment. Cached for 60 seconds.
- **Access:** `doctor`
- **Query Parameters:** `appointment_id` (required, integer `Appointment.id`)
- **Responses:** `200 OK`: `{"treatment": {...}}` (or `{"treatment": null}` if none recorded yet)

#### `POST /treatment`
Creates a treatment record for an appointment.
- **Access:** `doctor`
- **Query Parameters:** `appointment_id` (required, integer `Appointment.id`)
- **Request Body (JSON):**
  - Required: `visit_type` (string), `medicines` (string; JSON-serialized list/string expected by the frontend)
  - Optional: `test_done`, `diagnosis`, `prescription`
- **Responses:** `201 Created`: `{"message": "Treatment created successfully!"}`

#### `PUT /treatment`
Updates an existing treatment record for an appointment.
- **Access:** `doctor`
- **Query Parameters:** `appointment_id` (required, integer `Appointment.id`)
- **Request Body (JSON):** Optional `visit_type`, `test_done`, `diagnosis`, `prescription`, `medicines`
- **Responses:** `200 OK`: `{"message": "Treatment updated successfully!"}` / `400 Bad Request`

#### `GET /treatment/history`
Lists all treatment records for appointments between a specific patient and doctor. Cached for 60 seconds.
- **Access:** Authenticated (`@jwt_required`)
- **Query Parameters:** `patientId` (integer `Patient.id`), `doctorId` (integer `Doctor.id`)
- **Responses:**
  - `200 OK`:
    ```json
    {
      "patient_name": "Jane Doe",
      "doctor_name": "Dr. Smith",
      "department": "Cardiology",
      "treatments": [
        {
          "id": 1,
          "visit_type": "In-person",
          "test_done": "ECG",
          "diagnosis": "Normal sinus rhythm",
          "prescription": "Rest",
          "medicines": "[{\"name\":\"Aspirin\",\"dosage\":\"75mg\"}]"
        }
      ]
    }
    ```

#### `GET /export_csv`
Triggers the asynchronous Celery task (`csv_report`) to generate a CSV treatment report for a patient–doctor pair.
- **Access:** Public Flask route
- **Query Parameters:** `patientId` (integer `Patient.id`), `doctorId` (integer `Doctor.id`)
- **Responses:** `200 OK`: `{"task_id": "<celery_task_id>", "result": null}`

#### `GET /csv_result`
Polls the status of a Celery CSV export task.
- **Access:** Public Flask route
- **Query Parameters:** `id` (required, `<celery_task_id>`)
- **Responses:**
  - Pending: `{"state": "<CELERY_STATE>"}`
  - Completed: `{"state": "SUCCESS", "filename": "<generated_csv_filename>"}`

#### `GET /download_csv`
Downloads a generated CSV file from `backend/static/`.
- **Access:** Public Flask route
- **Query Parameters:** `filename` (string returned by `/csv_result`)
- **Responses:** CSV file attachment (`send_from_directory("static", filename, as_attachment=True)`).
