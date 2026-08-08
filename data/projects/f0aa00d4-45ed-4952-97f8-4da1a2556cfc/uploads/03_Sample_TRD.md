# Technical Requirements Document (TRD)

## Project: Simple Task Management System

**Version:** 1.0\
**Status:** Draft\
**Date:** August 8, 2026

## 1. Technical Objective

Build a small REST-based web application that implements the
requirements defined in the BRD and PRD.

## 2. Proposed Architecture

``` text
Browser / Frontend
        |
        v
   REST API
        |
        v
  Authentication
        |
        v
 Service Layer
        |
        v
 Repository / ORM
        |
        v
     MySQL
```

## 3. Technology Stack

  Layer            Technology
  ---------------- ------------------
  Frontend         React
  Backend          Python + FastAPI
  ORM              SQLAlchemy
  Database         MySQL
  Authentication   JWT
  API Format       REST + JSON
  Testing          Pytest
  Deployment       Docker

## 4. System Components

### 4.1 Frontend

Responsibilities: - Display login and registration forms. - Display task
dashboard. - Call backend REST APIs. - Validate basic user input. -
Display success and error messages.

### 4.2 API Layer

FastAPI endpoints expose authentication and task operations.

### 4.3 Service Layer

Contains business logic such as: - Task ownership validation. - Default
task status. - Priority validation. - Task completion logic.

### 4.4 Data Access Layer

SQLAlchemy handles database access.

### 4.5 Database

MySQL stores users and tasks.

## 5. Database Design

### users

  Column          Type           Constraints
  --------------- -------------- ------------------
  id              BIGINT         PK
  name            VARCHAR(100)   NOT NULL
  email           VARCHAR(255)   UNIQUE, NOT NULL
  password_hash   VARCHAR(255)   NOT NULL
  created_at      DATETIME       NOT NULL

### tasks

  Column        Type           Constraints
  ------------- -------------- -----------------------
  id            BIGINT         PK
  user_id       BIGINT         FK users.id, NOT NULL
  title         VARCHAR(200)   NOT NULL
  description   TEXT           NULL
  priority      VARCHAR(20)    NOT NULL
  status        VARCHAR(20)    NOT NULL
  due_date      DATE           NULL
  created_at    DATETIME       NOT NULL
  updated_at    DATETIME       NOT NULL

Relationship: One user can have many tasks.

## 6. REST API Specification

### Authentication

**POST /api/auth/register** - Request: name, email, password - Response:
created user information

**POST /api/auth/login** - Request: email, password - Response: JWT
access token

### Tasks

**POST /api/tasks** - Creates a task. - Requires authentication.

**GET /api/tasks** - Returns tasks belonging to the authenticated
user. - Query parameters: - `status` - `priority`

**GET /api/tasks/{task_id}** - Returns one task owned by the
authenticated user.

**PUT /api/tasks/{task_id}** - Updates an existing task.

**PATCH /api/tasks/{task_id}/complete** - Changes task status to
Completed.

**DELETE /api/tasks/{task_id}** - Deletes an existing task.

## 7. Example Create Task Request

``` json
{
  "title": "Complete project documentation",
  "description": "Prepare BRD, PRD and TRD documents",
  "priority": "High",
  "due_date": "2026-08-15"
}
```

## 8. Example Response

``` json
{
  "id": 101,
  "title": "Complete project documentation",
  "description": "Prepare BRD, PRD and TRD documents",
  "priority": "High",
  "status": "Pending",
  "due_date": "2026-08-15"
}
```

## 9. Authentication and Authorization

-   Passwords must be hashed using a strong password hashing algorithm.
-   JWT is used for authenticated API access.
-   Protected endpoints require a valid access token.
-   Every task query must be restricted using the authenticated user's
    ID.
-   A user attempting to access another user's task receives an
    authorization error.

## 10. Validation Rules

-   Email must have valid email format.
-   Password must meet minimum length requirements.
-   Task title cannot be empty.
-   Priority must be one of `Low`, `Medium`, `High`.
-   Status must be one of `Pending`, `Completed`.
-   Due date must be a valid date.

## 11. HTTP Status Codes

  Scenario                    Status
  ------------------------- --------
  Successful creation            201
  Successful request             200
  Invalid input                  400
  Authentication required        401
  Access denied                  403
  Resource not found             404
  Unexpected server error        500

## 12. Project Structure

``` text
task-management/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routers/
│   │   ├── services/
│   │   ├── repositories/
│   │   └── database.py
│   └── tests/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── App.jsx
│   └── package.json
├── docker-compose.yml
└── README.md
```

## 13. Testing Requirements

-   Unit tests for service-layer logic.
-   API tests for all authentication endpoints.
-   API tests for task CRUD operations.
-   Authorization tests proving users cannot access other users' tasks.
-   Validation tests for invalid priority, status, email, and missing
    title.
-   Basic integration test covering login → create task → complete task.

## 14. Deployment

The application should be containerized using Docker.

Required containers: 1. Frontend 2. Backend API 3. MySQL

Environment variables: - `DATABASE_URL` - `JWT_SECRET` - `JWT_EXPIRY` -
`APP_ENV`

Secrets must not be committed to source control.

## 15. Traceability

  BRD     PRD            TRD
  ------- -------------- -------------------------------
  BR-01   US-01, US-02   Auth APIs + JWT
  BR-02   US-03          POST /api/tasks + tasks table
  BR-03   US-04, US-06   GET/PATCH task APIs
  BR-04   US-05, US-07   PUT/DELETE task APIs
  BR-05   US-06          PATCH /complete
  BR-06   US-04          Query parameters

## 16. Definition of Done

A feature is considered complete when: - Implementation is completed. -
Unit and API tests pass. - Authentication and authorization are
verified. - API documentation is updated. - No critical defects remain.
