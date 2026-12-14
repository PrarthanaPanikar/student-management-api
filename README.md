# 🎓 Student Management API

<p align="center">
  <strong>A RESTful API built with FastAPI, featuring JWT Authentication, OAuth2 and Role-Based Authorization.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.15-blue?logo=python" alt="Python"/>
  <img src="https://img.shields.io/badge/FastAPI-Framework-009688?logo=fastapi" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/JWT-Authentication-black?logo=jsonwebtokens" alt="JWT"/>
  <img src="https://img.shields.io/badge/OpenAPI-3.1-green?logo=swagger" alt="OpenAPI"/>
  <img src="https://img.shields.io/badge/Status-Completed-success" alt="Status"/>
</p>

---

## 📌 Navigation

<p align="center">
  <a href="#-overview">Overview</a> •
  <a href="#-features">Features</a> •
  <a href="#-tech-stack">Tech Stack</a> •
  <a href="#-project-structure">Structure</a> •
  <a href="#-installation--setup">Installation</a> •
  <a href="#-api-endpoints">API Endpoints</a> •
  <a href="#-authentication--authorization">Authentication</a> •
  <a href="#-testing-the-api">Testing</a> •
  <a href="#-future-improvements">Future Work</a>
</p>

---

## 📖 Overview

The **Student Management API** is a RESTful backend application developed using FastAPI and Python.

It provides endpoints to retrieve student records, fetch individual student details and create new student records.

The project demonstrates API development concepts, including HTTP methods, request validation, JWT-based authentication, OAuth2 Password Bearer and Role-Based Access Control (RBAC).

Interactive API documentation is available through Swagger UI, making it easy to test and understand each endpoint.

## ✨ Features

- **Student Management:** Retrieve all students, fetch student details by ID and create new student records.
- **JWT Authentication:** Generate and verify JSON Web Tokens.
- **OAuth2 Password Bearer:** Authenticate users through username and password.
- **Role-Based Authorization:** Separate permissions for regular users and administrators.
- **Password Hashing:** Secure password hashing using Argon2.
- **CORS Middleware:** Configure cross-origin access for Swagger Editor.
- **Request Validation:** Validate incoming student data using Pydantic.
- **Interactive Documentation:** Explore and test endpoints using Swagger UI.
- **OpenAPI Specification:** API documentation maintained in YAML format.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| FastAPI | Backend API framework |
| Uvicorn | ASGI server |
| PyJWT | JWT generation and verification |
| OAuth2 | Password Bearer authentication |
| pwdlib | Password hashing |
| Argon2 | Password hashing algorithm |
| Pydantic | Request and response validation |
| Swagger UI | Interactive API testing |
| OpenAPI 3.1 | API specification |
| Git & GitHub | Version control |

## 📂 Project Structure

```text
student-management-api/
│
├── main.py              # FastAPI application
├── openapi.yaml         # OpenAPI specification
├── requirements.txt     # Python dependencies
├── README.md            # Project documentation
└── .gitignore           # Git ignored files
```

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/student-management-api.git
```

### 2. Navigate to the project directory

```bash
cd student-management-api
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the FastAPI application

```bash
python -m uvicorn main:app --reload
```

### 5. Open Swagger UI

Visit:

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

You can explore and execute the available API operations directly from the browser.

## 🔗 API Endpoints

| HTTP Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/token` | Login and generate JWT | Public |
| GET | `/students` | Retrieve all students | Authenticated |
| GET | `/students/{student_id}` | Retrieve student by ID | Authenticated |
| POST | `/students` | Create a new student | Admin only |
| GET | `/` | Welcome endpoint | Public |

### Example: GET all students

**Request:**

```http
GET /students
```

**Example response:**

```json
[
  {
    "id": 101,
    "name": "Anika",
    "course": "B.Tech CSE"
  },
  {
    "id": 102,
    "name": "Rahul",
    "course": "B.Tech IT"
  }
]
```

### Example: POST a new student

**Request:**

```http
POST /students
```

**Request body:**

```json
{
  "name": "Prarthana",
  "course": "B.Tech CSE"
}
```

**Successful response:**

```json
{
  "id": 103,
  "name": "Prarthana",
  "course": "B.Tech CSE"
}
```

## 🔐 Authentication & Authorization

The application implements JWT-based authentication using OAuth2 Password Bearer.

### Authentication workflow

1. User submits username and password to `/token`.
2. FastAPI verifies the supplied credentials.
3. The server generates a signed JWT access token.
4. The client sends the token in the Authorization header.
5. FastAPI validates the token before allowing access to protected endpoints.

**Authorization header:**

```http
Authorization: Bearer <access_token>
```

### Demo user accounts

| Username | Password | Role |
|---|---|---|
| student | student@123 | User |
| admin | admin@123 | Admin |

*These are demonstration credentials only. Do not use them in production.*

### Role-Based Access Control

| Operation | Regular User | Administrator |
|---|---|---|
| View all students | ✅ Allowed | ✅ Allowed |
| View student by ID | ✅ Allowed | ✅ Allowed |
| Create student | ❌ Denied | ✅ Allowed |

### HTTP status codes demonstrated

| Status Code | Meaning | Scenario |
|---|---|---|
| 200 | OK | Successful GET request |
| 201 | Created | Successful student creation |
| 401 | Unauthorized | Missing, invalid or expired token |
| 403 | Forbidden | User lacks administrator privileges |
| 404 | Not Found | Student ID does not exist |
| 422 | Unprocessable Entity | Invalid request data |

## 🧪 Testing the API

The API can be tested using the interactive Swagger UI.

**Demonstration sequence:**

1. Open `/docs`.
2. Login as a regular student.
3. Execute `GET /students` and verify the response.
4. Try `POST /students` as a regular user and observe the `403 Forbidden` response.
5. Logout and login as an administrator.
6. Execute `POST /students` and verify the `201 Created` response.
7. Retrieve the newly created student using `GET /students/{student_id}`.
8. Logout and test a protected endpoint to observe the `401 Unauthorized` response.

## 📄 OpenAPI Specification

The project includes an `openapi.yaml` file describing API operations, request parameters, response schemas and authentication requirements.

It can be viewed and edited using:

[Swagger Editor](https://editor.swagger.io/)

## 🚀 Future Improvements

- Integrate a persistent database such as PostgreSQL or MongoDB.
- Implement refresh tokens and token revocation.
- Add user registration and password management.
- Introduce update and delete operations.
- Move credentials and JWT secrets into environment variables.
- Add automated unit and integration tests.
- Implement production-ready configuration and deployment.

## ⚠️ Limitations

- Student records are currently stored in memory and are reset when the application restarts.
- User accounts are demonstration accounts.
- The JWT signing secret is generated at application startup, so tokens become invalid after a restart.
- This project is intended for learning and demonstration, not production deployment.

## 👩‍💻 Author

**Prarthana Panikar**

B.Tech – Computer Science and Engineering

---

<p align="center">
  <strong>Built with Python and FastAPI ❤️</strong>
</p>
