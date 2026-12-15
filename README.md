# Employee Management System (REST API)

A backend REST API built with **Django** and **Django REST Framework (DRF)** for managing employee records with **JWT authentication** (`djangorestframework-simplejwt` with token blacklisting), multi-field search, dynamic filtering, and pagination.

---

## Tech Stack

* **Backend:** Python, Django, Django REST Framework
* **Authentication:** SimpleJWT (`access` & `refresh` tokens + token blacklist)
* **Database:** SQLite (default)

---

## Setup & Installation

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate        # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install django djangorestframework djangorestframework-simplejwt django-cors-headers
   ```

3. **Run database migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Create a superuser (optional, for `/admin/`):**
   ```bash
   python manage.py createsuperuser
   ```

5. **Start the development server:**
   ```bash
   python manage.py runserver
   ```
   Base URL: `http://127.0.0.1:8000`

---

## URL Routes Overview

| Method | Endpoint | View | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register/` | `views.user_signup` | No |
| `POST` | `/api/auth/login/` | `views.user_login` | No |
| `POST` | `/api/auth/logout/` | `views.user_logout` | Yes |
| `GET`, `POST` | `/api/employees/` | `views.employee_list_create` | Yes |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/employees/<int:id>/` | `views.employee_view_update` | Yes |

---

## Authentication Guide

For all protected endpoints, pass the JWT **Access Token** in the request header:

```http
Authorization: Bearer <your_access_token>
```

### 1. User Register
* **Endpoint:** `POST /api/auth/register/`
* **Auth Required:** No
* **Request Body:**
  ```json
  {
    "email": "hr@company.com",
    "password": "StrongPassword123"
  }
  ```
* **Response (`201 Created`):**
  ```json
  {
    "id": 1,
    "email": "hr@company.com"
  }
  ```

### 2. User Login
* **Endpoint:** `POST /api/auth/login/`
* **Auth Required:** No
* **Request Body:**
  ```json
  {
    "email": "hr@company.com",
    "password": "StrongPassword123"
  }
  ```
* **Response (`200 OK`):**
  ```json
  {
    "refresh": "<refresh_token>",
    "access": "<access_token>",
    "user": {
      "id": 1,
      "email": "hr@company.com"
    }
  }
  ```

### 3. User Logout
* **Endpoint:** `POST /api/auth/logout/`
* **Auth Required:** Yes (`Authorization: Bearer <access_token>`)
* **Request Body:**
  ```json
  {
    "refresh": "<refresh_token>"
  }
  ```
* **Response (`205 Reset Content`):**
  ```json
  {
    "detail": "Successfully logged out."
  }
  ```

---

## Employee Endpoints

### 1. List All Employees
* **Endpoint:** `GET /api/employees/`
* **Auth Required:** Yes
* **Response (`200 OK`):**
  ```json
  {
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
      {
        "id": 1,
        "created_by_email": "hr@company.com",
        "employee_id": "EMP001",
        "full_name": "Arjun Nair",
        "email": "arjun.nair@company.com",
        "phone": "9876543210",
        "department": "Engineering",
        "designation": "Python Developer",
        "salary": "45000.00",
        "date_of_joining": "2026-12-12",
        "status": "Active",
        "created_at": "2026-12-12T07:00:00Z"
      }
    ]
  }
  ```

### 2. Add a New Employee
* **Endpoint:** `POST /api/employees/`
* **Auth Required:** Yes
* **Valid `status` choices:** `"Active"`, `"On Leave"`, `"Resigned"`, `"Terminated"` (defaults to `"Active"`)
* **Request Body:**
  ```json
  {
    "employee_id": "EMP001",
    "full_name": "Arjun Nair",
    "email": "arjun.nair@company.com",
    "phone": "9876543210",
    "department": "Engineering",
    "designation": "Python Developer",
    "salary": "45000.00",
    "date_of_joining": "2026-12-12",
    "status": "Active"
  }
  ```
* **Response (`201 Created`):** Returns the created employee object.

### 3. View Single Employee
* **Endpoint:** `GET /api/employees/<int:id>/`
* **Auth Required:** Yes
* **Response (`200 OK`):** Returns the matching employee object (`404 Not Found` if ID does not exist).

### 4. Update Employee (Full / Partial)
* **Endpoint:** `PUT /api/employees/<int:id>/` or `PATCH /api/employees/<int:id>/`
* **Auth Required:** Yes
* **Request Body (`PATCH` example):**
  ```json
  {
    "salary": "50000.00",
    "status": "On Leave"
  }
  ```
* **Response (`200 OK`):** Returns the updated employee object.

### 5. Delete Employee
* **Endpoint:** `DELETE /api/employees/<int:id>/`
* **Auth Required:** Yes
* **Response (`204 No Content`):**
  ```json
  {
    "detail": "Employee deleted successfully."
  }
  ```

---

## Search, Filtering & Pagination

Pass query parameters to `GET /api/employees/`:

| Parameter | Description | Example |
| :--- | :--- | :--- |
| `search` | Case-insensitive search across `employee_id`, `full_name`, `email`, `phone`, `department`, `designation`, and `status` | `?search=arjun` |
| `department` | Filter by exact department name (case-insensitive) | `?department=Engineering` |
| `designation` | Filter by exact designation (case-insensitive) | `?designation=Python Developer` |
| `status` | Filter by status (`Active`, `On Leave`, `Resigned`, `Terminated`) | `?status=Active` |
| `min_salary` | Minimum salary (`>=`) | `?min_salary=40000` |
| `max_salary` | Maximum salary (`<=`) | `?max_salary=60000` |
| `date_of_joining` | Exact joining date (`YYYY-MM-DD`) | `?date_of_joining=2026-12-12` |
| `joined_after` | Joined on or after date (`>=`) | `?joined_after=2026-01-01` |
| `joined_before` | Joined on or before date (`<=`) | `?joined_before=2026-12-31` |
| `page` | Page number (default: `1`) | `?page=2` |
| `page_size` | Items per page (default: `10`, max: `100`) | `?page_size=20` |

### Combined Query Example
```http
GET /api/employees/?department=Engineering&status=Active&min_salary=40000&page=1&page_size=10
```
