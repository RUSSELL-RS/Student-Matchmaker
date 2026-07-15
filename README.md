# Student-Matchmaker

## Domain

Tutors teach many subjects; students request help in subjects.

```
student ──< student_request >── subject ──< tutor_subject_xref >── tutor
```

| Entity | Role |
| --- | --- |
| `tutor` | People who teach one or more subjects |
| `subject` | Topics offered |
| `student` | People requesting help |
| `tutor_subject_xref` | Many-to-many link: which tutors teach which subjects |
| `student_request` | A student's request for help in a subject (can be matched to a tutor) |

### ER diagram

A rendered image is at [`docs/er_diagram.svg`](docs/er_diagram.svg); the Mermaid
source is [`docs/er_diagram.mermaid`](docs/er_diagram.mermaid). GitHub renders the
diagram below directly:

```mermaid
erDiagram
    TUTOR ||--o{ TUTOR_SUBJECT_XREF : teaches
    SUBJECT ||--o{ TUTOR_SUBJECT_XREF : "is taught in"
    STUDENT ||--o{ STUDENT_REQUEST : submits
    SUBJECT ||--o{ STUDENT_REQUEST : "is requested in"
    TUTOR |o--o{ STUDENT_REQUEST : "is matched to"

    TUTOR {
        int tutor_id PK
        varchar first_name
        varchar last_name
        varchar email UK
        varchar phone
        text bio
        decimal hourly_rate
        tinyint active
        timestamp created_at
    }
    SUBJECT {
        int subject_id PK
        varchar name UK
        varchar category
        varchar level
        timestamp created_at
    }
    STUDENT {
        int student_id PK
        varchar first_name
        varchar last_name
        varchar email UK
        varchar phone
        varchar grade_level
        timestamp created_at
    }
    TUTOR_SUBJECT_XREF {
        int tutor_id PK "FK"
        int subject_id PK "FK"
        varchar proficiency
        timestamp created_at
    }
    STUDENT_REQUEST {
        int request_id PK
        int student_id FK
        int subject_id FK
        enum status
        int matched_tutor_id FK
        varchar notes
        timestamp requested_at
    }
```

## Architecture

Three layers, each building on the framework's `ApplicationBase`:

```
main.py  ──►  UserInterface      (presentation layer — rich console)
                  │
                  ▼
              AppServices        (service layer — validation & orchestration)
                  │
                  ▼
       MySQLPersistenceWrapper   (persistence layer — pooled, parameterized SQL)
                  │
                  ▼
                MySQL
```

## Requirements

- Python 3.10 or newer (developed and tested on 3.12; the code uses
  structural pattern matching / `match`–`case`, which requires 3.10+)
- MySQL server on `localhost:3306`
- [pipenv](https://pipenv.pypa.io/)

## Setup

```bash
pipenv --python 3.12
pipenv install
```

## Configuration

Database connection lives in `config/matchmaker_app_config.json`. Defaults:

| Setting | Value |
| --- | --- |
| database | `student_matchmaker` |
| user | `root` |
| password | *(empty)* |
| host | `localhost` |
| port | `3306` |

> Change the `user`, `password`, and `port` to match your MySQL install.
> Application logging is configured in `app_settings.json`.

## Database scripts (drop & recreate)

The database can be dropped and recreated automatically from scripts. The
schema script is a **fully idempotent clean rebuild**: it drops the entire
database and recreates it from scratch, so it always yields a pristine
schema no matter the prior state.

| Script | What it does |
| --- | --- |
| `sql/01_schema.sql` | `DROP DATABASE` + `CREATE DATABASE` + all tables, FKs, indexes |
| `sql/02_seed.sql` | Loads sample data |
| `sql/99_reset.sql` | Standalone teardown — drops the database |
| `bin/db_init.sh` | Runs `01_schema.sql` then `02_seed.sql` (clean build + seed) |
| `bin/db_reset.sh` | Runs `99_reset.sql` then `db_init.sh` (explicit teardown + rebuild) |

```bash
./bin/db_init.sh          # drop, recreate schema, load seed data
./bin/db_reset.sh         # tear down and rebuild from scratch
```

Both accept env-var overrides for the connection:

```bash
DB_USER=root DB_PASS=secret DB_PORT=3306 ./bin/db_init.sh
```

## Run

```bash
./bin/run.sh
# or:
PYTHONPATH=src pipenv run python src/main.py -c config/matchmaker_app_config.json
```

## Test

Unit tests mock the persistence layer, so no database is required:

```bash
./bin/test.sh             # runs pytest against tests/
```

## Features

From the main menu you can:

- Manage tutors, subjects, and students (full create / read / update / delete)
- Assign subjects to tutors and manage those links (the many-to-many)
- Create student requests and match them to a qualifying tutor
- Search: find the active tutors who teach a given subject
- Reports: tutors per subject, subjects per tutor, open requests with
  candidate-tutor counts, and coverage gaps (subjects with no active tutor)

## Build phases

- [x] **Phase 0** — Scaffold, framework rename, runnable rich main menu
- [x] **Phase 1** — Database schema, seed data, init/reset scripts
- [x] **Phase 2** — Persistence layer (pooled CRUD, search, reports)
- [x] **Phase 3** — Service layer (validation, orchestration)
- [x] **Phase 4** — Presentation layer (full rich console UI)
- [x] **Phase 5** — Tests and end-to-end verification

## Project layout

```
src/main.py
src/studentmatchmaker/
    application_base.py   logging.py   settings.py   errors.py
    domain/               tutor.py  subject.py  student.py  request.py
    presentation_layer/   user_interface.py
    service_layer/        app_services.py
    persistence_layer/    mysql_persistence_wrapper.py
sql/    01_schema.sql  02_seed.sql  99_reset.sql
bin/    run.sh  db_init.sh  db_reset.sh  test.sh
tests/  test_services.py  test_domain.py
config/matchmaker_app_config.json
app_settings.json
Pipfile
```
