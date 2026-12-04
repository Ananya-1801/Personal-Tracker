# Practice Tracker

# Personal Practice Tracker

A REST API for tracking coding practice across platforms, organizing problems by topic and difficulty, and recording progress and time spent solving problems.

Built with FastAPI, PostgreSQL, SQLAlchemy and Docker as a hands-on backend engineering project.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-red)

## Features

- Create, retrieve, partially update and delete coding practice records.
- Track platform, title, topic, difficulty, status, time spent, date and notes.
- Validate requests using Pydantic schemas and enum constraints.
- Handle missing resources and invalid updates with appropriate HTTP status codes.
- Persist records in PostgreSQL using a named Docker volume.
- Explore and manually test endpoints through interactive Swagger documentation.

## Technology stack

| Component | Technology |
| --- | --- |
| Language | Python |
| Web framework | FastAPI |
| ASGI server | Uvicorn |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy |
| Database driver | psycopg2 |
| Data validation | Pydantic |
| Database container | Docker |
| API documentation | OpenAPI / Swagger UI |
| Version control | Git and GitHub |
| CI | Basic GitHub Actions workflow |

## Architecture

```mermaid
flowchart TD
    A[Client / Swagger UI] <-->|HTTP - port 8000| B[Uvicorn / FastAPI]
    B --> C[Pydantic schemas - validation and serialization]
    B --> D[CRUD routes - main.py]
    D --> E[SQLAlchemy models and sessions]
    E <-->|psycopg2 - host port 5433| F[PostgreSQL container - port 5432]
    F --- G[(tracker_pgdata volume)]
```

The API validates incoming data, obtains a database session through dependency injection, performs ORM operations and returns serialized responses. PostgreSQL runs in Docker; the Python API currently runs on the host machine.

## Project structure

Key files and directories:

```text
Personal-Tracker/
├── .github/
│   └── workflows/
│       └── ci.yml
├── app/
│   ├── main.py          # API routes and CRUD logic
│   ├── db.py            # Engine and session management
│   ├── models.py        # SQLAlchemy table mapping
│   └── schemas.py       # Pydantic request/response schemas
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting started

### Prerequisites

- Python 3.10 or later (with support for the project's installed dependencies)
- Git
- Docker Desktop or a running Docker Engine

### 1. Clone the repository

Copy the repository's HTTPS clone URL from GitHub's **Code** menu and run:

```powershell
git clone <repository-url>
cd Personal-Tracker
```

### 2. Set up the Python environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 3. Start PostgreSQL

For a new local setup, create the database container:

```powershell
docker run --name tracker-db -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=tracker -p 127.0.0.1:5433:5432 -v tracker_pgdata:/var/lib/postgresql/data -d postgres:16
```

The host port is `5433` to avoid a conflict with PostgreSQL's default port `5432`. The named volume persists database files across container restarts.

If the container already exists, do not recreate it. Run:

```powershell
docker start tracker-db
```

Check database readiness:

```powershell
docker exec tracker-db pg_isready -U postgres -d tracker
```

### 4. Configure the database connection

Set the connection URL in the current PowerShell session:

```powershell
$env:DATABASE_URL = "postgresql+psycopg2://postgres:postgres@127.0.0.1:5433/tracker"
```

The credentials shown are for local development only. Use secure credentials and environment variables for other environments; never commit real secrets.

### 5. Start the API

```powershell
uvicorn app.main:app --reload
```

The application creates missing tables on startup. Existing table structures are not automatically migrated.

- API: http://127.0.0.1:8000/
- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI schema: http://127.0.0.1:8000/openapi.json
- Database connectivity check: http://127.0.0.1:8000/db-check

## API endpoints

| Method | Endpoint | Description | Success status |
| --- | --- | --- | --- |
| GET | `/` | Application status | 200 |
| GET | `/db-check` | Database connectivity check | 200 |
| POST | `/problems` | Create a practice record | 201 |
| GET | `/problems` | List all practice records | 200 |
| GET | `/problems/{problem_id}` | Retrieve one record | 200 |
| PATCH | `/problems/{problem_id}` | Partially update a record | 200 |
| DELETE | `/problems/{problem_id}` | Delete a record | 204 |

### Create a problem

`POST /problems`

```json
{
  "platform": "leetcode",
  "title": "Valid Parentheses",
  "topic": "stack",
  "difficulty": "easy",
  "status": "solved",
  "minutes_taken": 20
}
```

Example response (`201 Created`):

```json
{
  "id": 1,
  "platform": "leetcode",
  "title": "Valid Parentheses",
  "topic": "stack",
  "difficulty": "easy",
  "status": "solved",
  "minutes_taken": 20,
  "solved_on": "2026-12-03",
  "notes": null
}
```

The ID and default date depend on the database and execution date.

### Update selected fields

`PATCH /problems/1`

```json
{
  "status": "revisit",
  "minutes_taken": 30
}
```

Only explicitly supplied fields are updated. Omitted fields retain their previous values. Explicit null values are rejected for required database fields.

### Delete a problem

`DELETE /problems/1`

Returns `204 No Content` on success. Subsequent retrieval of the deleted record returns `404 Not Found`.

Use the actual ID of your record when testing these endpoints.

## Data model

| Field | Type | Description |
| --- | --- | --- |
| `id` | Integer | Primary key |
| `platform` | String | Coding platform |
| `title` | String | Problem title |
| `topic` | String | Algorithm or data structure topic |
| `difficulty` | String / enum | `easy`, `medium`, `hard` |
| `status` | String / enum | `solved`, `attempted`, `revisit`; defaults to `solved` |
| `minutes_taken` | Optional integer | Non-negative time spent |
| `solved_on` | Date | Defaults to current date when omitted on creation |
| `notes` | Optional text | Additional observations |

## Validation and error handling

- `404 Not Found`: requested problem does not exist.
- `422 Unprocessable Content`: invalid enum values, negative time, invalid ID format or explicit null updates to required fields.
- `204 No Content`: successful deletion without a response body.

Pydantic validates incoming data; application-level checks enforce additional update constraints.

## Testing

The following scenarios were manually verified during development:

- [x] Create a valid problem and retrieve it from PostgreSQL.
- [x] List all records and retrieve a record by ID.
- [x] Return 404 for a nonexistent record.
- [x] Partially update a record without modifying omitted fields.
- [x] Reject invalid values and null updates to required fields.
- [x] Delete a record and confirm it is no longer available.
- [x] Verify data persists after restarting PostgreSQL and the API.

GitHub Actions currently provides a basic CI check. Automated CRUD and integration tests are planned; the existing CI check is not evidence of automated API test coverage.

## Engineering decisions and lessons

- Separated database configuration, ORM models, validation schemas and route logic to maintain clear responsibilities.
- Used request-scoped database sessions and explicit commits for database writes.
- Implemented partial updates using `model_dump(exclude_unset=True)` to distinguish omitted fields from explicitly supplied values.
- Resolved a host port conflict through Docker port mapping.
- Corrected an ORM/database column mismatch through a manual SQL schema change, illustrating the need for database migrations.
- Used feature branches, commits and pull requests to manage development.

## Stopping the application

Stop Uvicorn using `Ctrl+C`, then stop the database container:

```powershell
docker stop tracker-db
```

The named volume retains the database records. Avoid removing the volume unless you intend to erase the stored data.

## Roadmap

- [ ] Filtering, searching, sorting and pagination
- [ ] Automated API tests with pytest
- [ ] Database migrations with Alembic
- [ ] Dockerize the backend and introduce Docker Compose
- [ ] Analytics dashboard and progress visualization
- [ ] Authentication and deployment

## Project status

The foundational CRUD backend is implemented and manually tested for local development. This is an evolving learning project, not a production-ready service.
