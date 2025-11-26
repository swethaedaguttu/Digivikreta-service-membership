## Service Membership API

Backend API for a membership-based business (gym / coaching centre / salon) built with **FastAPI**, **SQLAlchemy**, and **SQLite** (easily switchable to PostgreSQL).  
It includes a real **database trigger** that keeps each member's `total_check_ins` in sync whenever a new attendance record is inserted.

---

## 1. Features
- **Members**
  - Create and list members.
  - Optional filter by `status` (e.g. `/members?status=active`).
  - Tracks `total_check_ins` (maintained by DB trigger).
- **Plans**
  - Create and list membership plans.
  - Each plan has `price` and `duration_days`.
- **Subscriptions**
  - Create subscription for a member.
  - `end_date` is automatically calculated as `start_date + duration_days - 1`.
  - Get current active subscription for a member.
- **Attendance**
  - Check a member in if they have an active subscription.
  - View all attendance records for a member.
- **Database trigger**
  - After each new attendance record, increments the member's `total_check_ins`.

---

## 2. Project Structure
```text
app/
├── database.py              # Database engine, session, trigger application
├── main.py                  # FastAPI application and router registration
├── models.py                # SQLAlchemy ORM models (Member, Plan, Subscription, Attendance)
├── schemas.py               # Pydantic request/response models
├── routers/                 # Route handlers grouped by resource
│   ├── members.py           # /members endpoints
│   ├── plans.py             # /plans endpoints
│   ├── subscriptions.py     # /subscriptions endpoints
│   └── attendance.py        # /attendance/check-in endpoint
└── services/
    └── subscription_service.py  # Shared subscription-related business logic

db/
└── triggers.sql             # AFTER INSERT trigger for attendance table

requirements.txt
README.md
```

---

## 3. Setup

### 3.1. Create and activate virtual environment

From the project root (`digivikreta-service-membership`):

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows PowerShell / Command Prompt
pip install --upgrade pip
pip install -r requirements.txt
```

### 3.2. Configure the database

By default the app uses **SQLite**:

- Default URL: `sqlite:///./membership.db`

To use **PostgreSQL**, create a `.env` file in the project root:

```text
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/membership
```

The value is read in `app/database.py`.

### 3.3. Database tables and trigger

On application startup:

- `app.database.init_db()` runs `Base.metadata.create_all()` to create tables.
- Then `db/triggers.sql` is executed to create the **AFTER INSERT** trigger on `attendance`.

You normally **do not need to do anything manually**.  
If you want to apply the trigger SQL yourself:

```bash
# SQLite (from project root)
sqlite3 membership.db < db/triggers.sql

# PostgreSQL (syntax may need minor adjustments)
psql "$DATABASE_URL" -f db/triggers.sql
```

---

## 4. Running the application

With the virtual environment active:

```bash
uvicorn app.main:app --reload
```

- API base URL: `http://127.0.0.1:8000`
- Interactive API docs (Swagger UI): `http://127.0.0.1:8000/docs`

You should see a `200` response if you call:

```bash
curl http://127.0.0.1:8000/health
```

---

## 5. Example requests (Happy path)

Below examples assume the app is running on `http://localhost:8000`.

### 5.1. Create a member

```bash
curl -X POST http://localhost:8000/members \
  -H "Content-Type: application/json" \
  -d '{"name":"Alice","phone":"+1555123456","status":"active"}'
```

### 5.2. Create a plan

```bash
curl -X POST http://localhost:8000/plans \
  -H "Content-Type: application/json" \
  -d '{"name":"Monthly","price":99.99,"duration_days":30}'
```

### 5.3. Create a subscription for a member

```bash
curl -X POST http://localhost:8000/subscriptions \
  -H "Content-Type: application/json" \
  -d '{"member_id":1,"plan_id":1,"start_date":"2025-01-01"}'
```

### 5.4. Get current subscription for a member

```bash
curl http://localhost:8000/members/1/current-subscription
```

### 5.5. Check a member in (attendance)

```bash
curl -X POST http://localhost:8000/attendance/check-in \
  -H "Content-Type: application/json" \
  -d '{"member_id":1}'
```

### 5.6. Get attendance history for a member

```bash
curl http://localhost:8000/members/1/attendance
```

---

## 6. Database trigger details

- **File:** `db/triggers.sql`
- **Trigger name:** `attendance_increment_total_check_ins`
- **Table:** `attendance`
- **Event:** `AFTER INSERT`
- **Behaviour:**  
  Whenever a new row is inserted into `attendance`, the trigger:
  - Reads `NEW.member_id`.
  - Runs:
    ```sql
    UPDATE members
    SET total_check_ins = COALESCE(total_check_ins, 0) + 1
    WHERE id = NEW.member_id;
    ```
- This trigger is executed automatically on each startup by `app/database.py::apply_triggers`.

---

## 7. Recommended screenshots

- **Members**
  - `POST /members` – filled request body and `201` response showing the new member.
  - `GET /members` (optionally `?status=active`) – list including `total_check_ins`.
- **Plans**
  - `POST /plans` – plan creation with `name`, `price`, `duration_days` and `201` response.
  - `GET /plans` – list of available plans.
- **Subscriptions**
  - `POST /subscriptions` – request with `member_id`, `plan_id`, `start_date` and response showing computed `end_date`.
  - `GET /members/{member_id}/current-subscription` – active subscription for the member.
- **Attendance & trigger**
  - `POST /attendance/check-in` – successful check-in (`200` response).
  - `GET /members/{member_id}/attendance` – list of attendance records.
  - `GET /members/{member_id}` (or `GET /members`) – `total_check_ins` value after one or more check-ins to demonstrate the trigger.

You can capture these from the Swagger UI (`/docs`) and store them under the `screenshots/` directory.

---

## 8. Optional tests and extensions

- **Automated tests**
  - Basic happy-path tests are provided in `tests/test_api_basic.py`.
  - To run them:
    ```bash
    pytest
    ```
- **Additional possible features**
  - Soft delete / deactivate members.
  - Multiple concurrent subscriptions with more complex rules.
  - Pagination and sorting for list endpoints.

---

Thank you for using the Service Membership API.