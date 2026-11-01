from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.concurrency import run_in_threadpool
from starlette.middleware.sessions import SessionMiddleware

from pydantic import BaseModel, Field
from passlib.context import CryptContext
from fastapi import WebSocket, WebSocketDisconnect
import os
import sqlite3
import json
import asyncio
import database
import csv
from pathlib import Path
from datetime import date, timedelta
from typing import Literal
from gemini_service import generate_gemini_response
from dotenv import load_dotenv


load_dotenv()

# =========================================
# COMMON DATABASE PATH
# =========================================

DB_PATH = Path(__file__).resolve().parent / "journeyquest.db"

# =========================================
# COLLEGE DATABASE SETUP
# =========================================


def setup_college_database():
    # Use the folder containing app.py to locate the database and JSON file.
    base_dir = Path(__file__).resolve().parent
    database_path = base_dir / "journeyquest.db"
    college_data_path = base_dir / "college_data.json"

    conn = sqlite3.connect(database_path)

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS colleges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                city TEXT NOT NULL,
                district TEXT NOT NULL,
                location TEXT,
                facilities TEXT,
                admission_info TEXT,
                official_website TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS college_programs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                college_id INTEGER NOT NULL,
                program_name TEXT NOT NULL,
                FOREIGN KEY (college_id)
                    REFERENCES colleges(id)
                    ON DELETE CASCADE,
                UNIQUE (college_id, program_name)
            )
        """)

        # Read the college data from the JSON file.
        if not college_data_path.exists():
            print(f"College data file not found: {college_data_path}")
            conn.commit()
            return

        with open(college_data_path, "r", encoding="utf-8") as file:
            colleges = json.load(file)

        # Add colleges and their programs to the database.
        for college in colleges:
            cursor.execute("""
                SELECT id FROM colleges
                WHERE name = ? AND city = ?
            """, (college["name"], college["city"]))

            existing_college = cursor.fetchone()

            if existing_college:
                college_id = existing_college[0]
            else:
                cursor.execute("""
                    INSERT INTO colleges (
                        name, city, district, location,
                        facilities, admission_info, official_website
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    college["name"],
                    college["city"],
                    college["district"],
                    college.get("location", ""),
                    json.dumps(college.get("facilities", [])),
                    college.get("admission_info", ""),
                    college.get("official_website", "")
                ))

                college_id = cursor.lastrowid

            for program in college.get("programs", []):
                cursor.execute("""
                    INSERT OR IGNORE INTO college_programs
                    (college_id, program_name)
                    VALUES (?, ?)
                """, (college_id, program))

        conn.commit()
        print(f"Loaded {len(colleges)} college records from college_data.json")

    except (json.JSONDecodeError, KeyError, sqlite3.Error) as error:
        conn.rollback()
        print(f"College database setup failed: {error}")
        raise

    finally:
        conn.close()



# =========================================
# SCHOLARSHIP DATABASE SETUP
# =========================================



def setup_scholarship_database():
    database_path = DB_PATH
    csv_path = Path(__file__).resolve().parent / "scholarship.csv"

    conn = sqlite3.connect(database_path)

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scholarships (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                state TEXT NOT NULL DEFAULT 'All India',
                education_level TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'All',
                income_limit REAL,
                minimum_marks REAL,
                scholarship_type TEXT NOT NULL DEFAULT 'Government',
                benefit_amount REAL NOT NULL DEFAULT 0,
                deadline TEXT,
                description TEXT,
                official_website TEXT,
                document_effort INTEGER NOT NULL DEFAULT 1
            )
        """)

        # Import CSV records only when the table is empty
        count = cursor.execute(
            "SELECT COUNT(*) FROM scholarships"
        ).fetchone()[0]

        if count == 0:
            if not csv_path.exists():
                print("WARNING: scholarship.csv not found!")
            else:
                with open(
                    csv_path,
                    "r",
                    encoding="utf-8-sig",
                    newline=""
                ) as file:

                    reader = csv.DictReader(file)

                    required_columns = {
                        "name", "state", "education_level",
                        "category", "income_limit", "minimum_marks",
                        "scholarship_type", "benefit_amount",
                        "deadline", "description",
                        "official_website", "document_effort"
                    }

                    if not required_columns.issubset(
                        set(reader.fieldnames or [])
                    ):
                        raise ValueError(
                            "Scholarship CSV columns do not match "
                            "the required database columns."
                        )

                    inserted = 0

                    for row in reader:

                        if not row.get("name", "").strip():
                            continue

                        def number_or_none(value):
                            value = (value or "").strip()
                            return float(value) if value else None

                        cursor.execute("""
                            INSERT INTO scholarships (
                                name, state, education_level,
                                category, income_limit, minimum_marks,
                                scholarship_type, benefit_amount,
                                deadline, description,
                                official_website, document_effort
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            row["name"].strip(),
                            row["state"].strip() or "All India",
                            row["education_level"].strip(),
                            row["category"].strip() or "All",
                            number_or_none(row["income_limit"]),
                            number_or_none(row["minimum_marks"]),
                            row["scholarship_type"].strip() or "Government",
                            number_or_none(row["benefit_amount"]) or 0,
                            row["deadline"].strip() or None,
                            row["description"].strip(),
                            row["official_website"].strip(),
                            int(row["document_effort"].strip() or 1)
                        ))

                        inserted += 1

                print(f"Scholarships imported: {inserted}")

        else:
            print(f"Scholarship records already exist: {count}")

        conn.commit()
        print("Scholarship database is ready.")

    except Exception as error:
        conn.rollback()
        print(f"Scholarship database setup failed: {error}")
        raise

    finally:
        conn.close()


def setup_chat_database():
    database_path = Path(__file__).resolve().parent / "journeyquest.db"
    conn = sqlite3.connect(database_path)

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room TEXT NOT NULL,
                student_id TEXT NOT NULL,
                student_name TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT
                    (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_chat_room_id
            ON chat_messages(room, id)
        """)

        conn.commit()
        print("Student Corner chat database is ready.")

    finally:
        conn.close()

# Create tables and load college data when the app starts.
setup_college_database()

# Create the scholarships table when the app starts.
setup_scholarship_database()

# Create the chat table when the app starts.
setup_chat_database()

# =========================================
# FASTAPI APP
# =========================================

app = FastAPI()

# =========================================
# ACTIVITY TRACKER API
# =========================================

ACTIVITY_DB = Path(__file__).resolve().parent / "journeyquest.db"


def setup_activity_database():
    conn = sqlite3.connect(ACTIVITY_DB)

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                section TEXT NOT NULL,
                seconds INTEGER NOT NULL,
                activity_date TEXT NOT NULL
            )
        """)

        conn.commit()

    finally:
        conn.close()



@app.post("/api/activity")
async def save_activity(
    payload: dict,
    request: Request
):
    student_id = request.session.get("student_id")

    if not student_id:
        raise HTTPException(
            status_code=401,
            detail="Please log in first"
        )

    try:
        activity = ActivityPayload.model_validate(payload)
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    setup_activity_database()

    conn = sqlite3.connect(ACTIVITY_DB)

    try:
        conn.execute("""
            INSERT INTO activity_logs (
                student_id,
                section,
                seconds,
                activity_date
            )
            VALUES (?, ?, ?, ?)
        """, (
            student_id,
            activity.section,
            activity.seconds,
            date.today().isoformat()
        ))

        conn.commit()

        return {"message": "Activity saved successfully"}

    finally:
        conn.close()



@app.get("/api/activity")
async def get_activity(
    request: Request,
    period: Literal["week", "month"] = "week"
):
    student_id = request.session.get("student_id")

    if not student_id:
        raise HTTPException(
            status_code=401,
            detail="Please log in first"
        )

    setup_activity_database()

    today = date.today()
    days = 7 if period == "week" else 30
    start_date = today - timedelta(days=days - 1)

    conn = sqlite3.connect(ACTIVITY_DB)
    conn.row_factory = sqlite3.Row

    try:
        rows = conn.execute("""
            SELECT
                activity_date,
                section,
                SUM(seconds) AS total_seconds
            FROM activity_logs
            WHERE student_id = ?
              AND activity_date BETWEEN ? AND ?
            GROUP BY activity_date, section
        """, (
            student_id,
            start_date.isoformat(),
            today.isoformat()
        )).fetchall()

        sections = {
            "roadmap": 0,
            "college": 0,
            "scholarship": 0,
            "assistant": 0
        }

        daily = {}

        for i in range(days):
            day = start_date + timedelta(days=i)
            daily[day.isoformat()] = 0

        for row in rows:
            section = row["section"]
            seconds = row["total_seconds"]
            activity_date = row["activity_date"]

            if section in sections:
                sections[section] += seconds

            if activity_date in daily:
                daily[activity_date] += seconds

        return {
            "total_seconds": sum(sections.values()),
            "sections": sections,
            "daily": [
                {
                    "date": day,
                    "seconds": seconds
                }
                for day, seconds in daily.items()
            ]
        }

    finally:
        conn.close()

# =========================================
# SESSION MIDDLEWARE
# =========================================

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET")
)


import asyncio

chat_connections: set[WebSocket] = set()
chat_lock = asyncio.Lock()


@app.websocket("/ws/student-corner")
async def student_corner_websocket(websocket: WebSocket):
    # Identify the student through the existing login session.
    student_id = websocket.session.get("student_id")
    student_name = websocket.session.get("student_name")

    if not student_id or not student_name:
        await websocket.close(code=1008)
        return

    await websocket.accept()

    async with chat_lock:
        chat_connections.add(websocket)

    try:
        # Send the latest 50 messages to the newly connected student.
        def load_recent_messages():
            conn = sqlite3.connect(
                Path(__file__).resolve().parent / "journeyquest.db"
            )
            conn.row_factory = sqlite3.Row
            try:
                rows = conn.execute("""
                    SELECT student_name, message, created_at
                    FROM chat_messages
                    WHERE room = 'common'
                    ORDER BY id DESC
                    LIMIT 50
                """).fetchall()
                return [dict(row) for row in reversed(rows)]
            finally:
                conn.close()

        history = await run_in_threadpool(load_recent_messages)
        await websocket.send_json({
            "type": "history",
            "messages": history
        })

        while True:
            data = await websocket.receive_json()
            message = data.get("message", "")

            if not isinstance(message, str):
                continue

            message = message.strip()

            if not message or len(message) > 1000:
                continue

            def save_message():
                conn = sqlite3.connect(
                    Path(__file__).resolve().parent / "journeyquest.db"
                )
                try:
                    cursor = conn.execute("""
                        INSERT INTO chat_messages
                            (room, student_id, student_name, message)
                        VALUES ('common', ?, ?, ?)
                    """, (str(student_id), student_name, message))
                    conn.commit()

                    row = conn.execute("""
                        SELECT created_at FROM chat_messages WHERE id = ?
                    """, (cursor.lastrowid,)).fetchone()

                    return {
                        "student_name": student_name,
                        "message": message,
                        "created_at": row[0]
                    }
                finally:
                    conn.close()

            saved = await run_in_threadpool(save_message)

            async with chat_lock:
                connections = list(chat_connections)

            for connection in connections:
                try:
                    await connection.send_json({
                        "type": "message",
                        "message": saved
                    })
                except Exception:
                    async with chat_lock:
                        chat_connections.discard(connection)

    except WebSocketDisconnect:
        pass
    finally:
        async with chat_lock:
            chat_connections.discard(websocket)


@app.get("/student-corner", response_class=HTMLResponse)
async def student_corner_page(request: Request):
    if not request.session.get("student_id"):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"request": request}
        )

    return templates.TemplateResponse(
        request=request,
        name="student_corner.html",
        context={
            "request": request,
            "student_name": request.session.get(
                "student_name", "Student"
            )
        }
    )


# =========================================
# STATIC FILES
# =========================================

app.mount(
    "/static",
    StaticFiles(directory=Path(__file__).resolve().parent / "static"),
    name="static"
)


# =========================================
# HTML TEMPLATES
# =========================================

templates = Jinja2Templates(
    directory="templates"
)


# =========================================
# PASSWORD HASHING
# =========================================

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


# =========================================
# REGISTRATION MODEL
# =========================================

class StudentRegister(BaseModel):

    full_name: str
    student_id: str
    email: str
    education: str
    password: str
    confirm_password: str


# =========================================
# LOGIN MODEL
# =========================================

class StudentLogin(BaseModel):

    student_id: str
    password: str


# =========================================
# TASK MODELS
# =========================================

class TaskCreate(BaseModel):

    title: str


class TaskUpdate(BaseModel):

    completed: bool



# =========================================
# HOME / LANDING PAGE
# =========================================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


# =========================================
# LOGIN PAGE
# =========================================

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


# =========================================
# REGISTER STUDENT
# =========================================

@app.post("/api/register")
async def register_student(student: StudentRegister):

    # -------------------------------------
    # Check passwords
    # -------------------------------------

    if student.password != student.confirm_password:

        raise HTTPException(
            status_code=400,
            detail="Passwords do not match"
        )


    # -------------------------------------
    # Hash password
    # -------------------------------------

    hashed_password = pwd_context.hash(
        student.password
    )


    # -------------------------------------
    # Connect to database
    # -------------------------------------

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()


    try:

        # ---------------------------------
        # Insert student
        # ---------------------------------

        cursor.execute(
            """
            INSERT INTO students
            (
                full_name,
                student_id,
                email,
                education,
                password
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                student.full_name,
                student.student_id,
                student.email,
                student.education,
                hashed_password
            )
        )


        # ---------------------------------
        # Save changes
        # ---------------------------------

        conn.commit()


        return {
            "message":
            "Account created successfully!"
        }


    except sqlite3.IntegrityError:

        raise HTTPException(
            status_code=400,
            detail="Student ID or Email already exists"
        )


    finally:

        conn.close()


# =========================================
# LOGIN STUDENT
# =========================================

@app.post("/api/login")
async def login_student(
    student: StudentLogin,
    request: Request
):

    # -------------------------------------
    # Connect to database
    # -------------------------------------

    conn = sqlite3.connect(
        "journeyquest.db"
    )

    cursor = conn.cursor()


    # -------------------------------------
    # Find student
    # -------------------------------------

    cursor.execute(
        """
        SELECT
            id,
            full_name,
            student_id,
            email,
            education,
            password
        FROM students
        WHERE student_id = ?
        """,
        (
            student.student_id,
        )
    )


    user = cursor.fetchone()


    # -------------------------------------
    # Close database
    # -------------------------------------

    conn.close()


    # -------------------------------------
    # Student ID not found
    # -------------------------------------

    if user is None:

        raise HTTPException(
            status_code=401,
            detail="Student ID not found"
        )


    # -------------------------------------
    # Get stored password
    # -------------------------------------

    stored_password = user[5]


    # -------------------------------------
    # Verify password
    # -------------------------------------

    if not pwd_context.verify(
        student.password,
        stored_password
    ):

        raise HTTPException(
            status_code=401,
            detail="Incorrect password"
        )


    # =====================================
    # CREATE LOGIN SESSION
    # =====================================

    request.session["student_id"] = user[2]

    request.session["student_name"] = user[1]


    # -------------------------------------
    # Login successful
    # -------------------------------------

    return {
        "message": "Login successful!"
    }


# =====================================================
# TODO LIST APIs
# =====================================================


# =========================================
# GET STUDENT TASKS
# =========================================

@app.get("/api/tasks")
async def get_tasks(request: Request):

    # -------------------------------------
    # Check login
    # -------------------------------------

    student_id = request.session.get(
        "student_id"
    )


    if student_id is None:

        raise HTTPException(
            status_code=401,
            detail="Please login first"
        )


    # -------------------------------------
    # Connect database
    # -------------------------------------

    conn = sqlite3.connect(
        "journeyquest.db"
    )

    cursor = conn.cursor()


    # -------------------------------------
    # Get student's tasks
    # -------------------------------------

    cursor.execute(
        """
        SELECT
            id,
            title,
            completed
        FROM tasks
        WHERE student_id = ?
        ORDER BY id DESC
        """,
        (
            student_id,
        )
    )


    rows = cursor.fetchall()


    conn.close()


    # -------------------------------------
    # Return tasks
    # -------------------------------------

    return [
        {
            "id": row[0],
            "title": row[1],
            "completed": bool(row[2])
        }
        for row in rows
    ]


# =========================================
# CREATE TASK
# =========================================

@app.post("/api/tasks")
async def create_task(
    task: TaskCreate,
    request: Request
):

    # -------------------------------------
    # Check login
    # -------------------------------------

    student_id = request.session.get(
        "student_id"
    )


    if student_id is None:

        raise HTTPException(
            status_code=401,
            detail="Please login first"
        )


    # -------------------------------------
    # Validate title
    # -------------------------------------

    title = task.title.strip()


    if title == "":

        raise HTTPException(
            status_code=400,
            detail="Task title cannot be empty"
        )


    # -------------------------------------
    # Connect database
    # -------------------------------------

    conn = sqlite3.connect(
        "journeyquest.db"
    )

    cursor = conn.cursor()


    # -------------------------------------
    # Insert task
    # -------------------------------------

    cursor.execute(
        """
        INSERT INTO tasks
        (
            student_id,
            title,
            completed
        )
        VALUES (?, ?, ?)
        """,
        (
            student_id,
            title,
            0
        )
    )


    task_id = cursor.lastrowid


    conn.commit()

    conn.close()


    # -------------------------------------
    # Return created task
    # -------------------------------------

    return {
        "id": task_id,
        "title": title,
        "completed": False
    }


# =========================================
# UPDATE TASK
# =========================================

@app.put("/api/tasks/{task_id}")
async def update_task(
    task_id: int,
    task: TaskUpdate,
    request: Request
):

    # -------------------------------------
    # Check login
    # -------------------------------------

    student_id = request.session.get(
        "student_id"
    )


    if student_id is None:

        raise HTTPException(
            status_code=401,
            detail="Please login first"
        )


    # -------------------------------------
    # Connect database
    # -------------------------------------

    conn = sqlite3.connect(
        "journeyquest.db"
    )

    cursor = conn.cursor()


    # -------------------------------------
    # Update only student's task
    # -------------------------------------

    cursor.execute(
        """
        UPDATE tasks
        SET completed = ?
        WHERE id = ?
        AND student_id = ?
        """,
        (
            int(task.completed),
            task_id,
            student_id
        )
    )


    if cursor.rowcount == 0:

        conn.close()

        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )


    conn.commit()

    conn.close()


    return {
        "message": "Task updated successfully",
        "completed": task.completed
    }


# =========================================
# DELETE TASK
# =========================================

@app.delete("/api/tasks/{task_id}")
async def delete_task(
    task_id: int,
    request: Request
):

    # -------------------------------------
    # Check login
    # -------------------------------------

    student_id = request.session.get(
        "student_id"
    )


    if student_id is None:

        raise HTTPException(
            status_code=401,
            detail="Please login first"
        )


    # -------------------------------------
    # Connect database
    # -------------------------------------

    conn = sqlite3.connect(
        "journeyquest.db"
    )

    cursor = conn.cursor()


    # -------------------------------------
    # Delete only student's task
    # -------------------------------------

    cursor.execute(
        """
        DELETE FROM tasks
        WHERE id = ?
        AND student_id = ?
        """,
        (
            task_id,
            student_id
        )
    )


    if cursor.rowcount == 0:

        conn.close()

        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )


    conn.commit()

    conn.close()


    return {
        "message": "Task deleted successfully"
    }


# =====================================================
# CAREER ROADMAP APIs
# =====================================================


# =========================================
# GET COURSES FOR A STREAM
# =========================================

@app.get("/api/roadmap/{stream_name}")
async def get_stream_courses(
    stream_name: str
):

    # -------------------------------------
    # Connect database
    # -------------------------------------

    conn = sqlite3.connect(
        "journeyquest.db"
    )

    cursor = conn.cursor()


    # -------------------------------------
    # Get courses
    # -------------------------------------

    cursor.execute(
        """
        SELECT
            courses.id,
            courses.name,
            courses.degree,
            courses.duration,
            courses.description
        FROM courses

        INNER JOIN course_streams
            ON courses.id = course_streams.course_id

        INNER JOIN streams
            ON streams.id = course_streams.stream_id

        WHERE LOWER(streams.name) = LOWER(?)

        ORDER BY courses.name
        """,
        (
            stream_name,
        )
    )


    courses = cursor.fetchall()


    conn.close()


    # -------------------------------------
    # No courses found
    # -------------------------------------

    if not courses:

        raise HTTPException(
            status_code=404,
            detail="Stream not found or no courses available"
        )


    # -------------------------------------
    # Return courses
    # -------------------------------------

    return [
        {
            "id": course[0],
            "name": course[1],
            "degree": course[2],
            "duration": course[3],
            "description": course[4]
        }

        for course in courses
    ]


# =========================================
# GET COURSE DETAILS
# =========================================

@app.get(
    "/api/roadmap/course/{course_id}"
)
async def get_course_details(
    course_id: int
):

    # -------------------------------------
    # Connect database
    # -------------------------------------

    conn = sqlite3.connect(
        "journeyquest.db"
    )

    cursor = conn.cursor()


    # -------------------------------------
    # Get course
    # -------------------------------------

    cursor.execute(
        """
        SELECT
            id,
            name,
            degree,
            duration,
            description,
            eligibility,
            subjects,
            entrance_exams,
            career_options
        FROM courses
        WHERE id = ?
        """,
        (
            course_id,
        )
    )

    course = cursor.fetchone()


    # -------------------------------------
    # Course not found
    # -------------------------------------

    if course is None:

        conn.close()

        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )


    # -------------------------------------
    # Get certifications
    # -------------------------------------

    cursor.execute(
        """
        SELECT
            id,
            name,
            provider,
            description,
            skills,
            level,
            duration,
            official_link
        FROM certifications
        WHERE course_id = ?
        ORDER BY name
        """,
        (
            course_id,
        )
    )

    certification_rows = cursor.fetchall()


    # -------------------------------------
    # Close database
    # -------------------------------------

    conn.close()


    # -------------------------------------
    # Convert certifications
    # -------------------------------------

    certifications = [

        {
            "id": certification[0],

            "name": certification[1],

            "provider": certification[2],

            "description": certification[3],

            "skills": certification[4],

            "level": certification[5],

            "duration": certification[6],

            "official_link": certification[7]
        }

        for certification in certification_rows

    ]


    # -------------------------------------
    # Return everything
    # -------------------------------------

    return {

        "id": course[0],

        "name": course[1],

        "degree": course[2],

        "duration": course[3],

        "description": course[4],

        "eligibility": course[5],

        "subjects": course[6],

        "entrance_exams": course[7],

        "career_options": course[8],

        "certifications": certifications

    }


# =========================================
# CAREER ROADMAP PAGE
# =========================================

@app.get(
    "/roadmap",
    response_class=HTMLResponse
)
async def roadmap_page(request: Request):

    student_id = request.session.get("student_id")

    if student_id is None:

        return templates.TemplateResponse(
            request=request,
            name="login.html"
        )

    return templates.TemplateResponse(
        request=request,
        name="roadmap.html",
        context={
            "request": request
        }
    )


# =========================================
# DASHBOARD PAGE
# =========================================

@app.get(
    "/dashboard",
    response_class=HTMLResponse
)
async def dashboard(
    request: Request
):

    # =====================================
    # CHECK LOGIN SESSION
    # =====================================

    student_id = request.session.get(
        "student_id"
    )


    # -------------------------------------
    # If not logged in
    # -------------------------------------

    if student_id is None:

        return templates.TemplateResponse(
            request=request,
            name="login.html"
        )


    # =====================================
    # GET STUDENT FROM DATABASE
    # =====================================

    conn = sqlite3.connect(
        "journeyquest.db"
    )

    cursor = conn.cursor()


    cursor.execute(
        """
        SELECT
            full_name,
            student_id,
            email,
            education

        FROM students

        WHERE student_id = ?
        """,
        (
            student_id,
        )
    )


    user = cursor.fetchone()


    conn.close()


    # -------------------------------------
    # Student no longer exists
    # -------------------------------------

    if user is None:

        request.session.clear()

        return templates.TemplateResponse(
            request=request,
            name="login.html"
        )


    # =====================================
    # CREATE STUDENT DATA
    # =====================================

    student_data = {

        "full_name": user[0],

        "student_id": user[1],

        "email": user[2],

        "education": user[3]

    }


    # =====================================
    # SHOW PERSONALIZED DASHBOARD
    # =====================================

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",

        context={
            "request": request,
            "student": student_data
        }
    )


# =========================================
# COLLEGES PAGE
# =========================================

@app.get(
    "/college",
    response_class=HTMLResponse
)
async def college_page(
    request: Request
):

    # =====================================
    # CHECK LOGIN SESSION
    # =====================================

    student_id = request.session.get(
        "student_id"
    )

    # -------------------------------------
    # If not logged in
    # -------------------------------------

    if student_id is None:

        return templates.TemplateResponse(
            request=request,
            name="login.html"
        )

    # =====================================
    # SHOW COLLEGES PAGE
    # =====================================

    return templates.TemplateResponse(
        request=request,
        name="college.html",
        context={
            "request": request
        }
    )


# =========================================
# SCHOLARSHIP HUB PAGE
# =========================================

@app.get(
    "/scholarship",
    response_class=HTMLResponse
)
async def scholarship_hub(
    request: Request
):

    # =====================================
    # CHECK LOGIN SESSION
    # =====================================

    student_id = request.session.get(
        "student_id"
    )

    # -------------------------------------
    # If not logged in
    # -------------------------------------

    if student_id is None:

        return templates.TemplateResponse(
            request=request,
            name="login.html"
        )

    # =====================================
    # SHOW SCHOLARSHIP PAGE
    # =====================================

    return templates.TemplateResponse(
        request=request,
        name="scholarship.html",
        context={
            "request": request
        }
    )


@app.get("/scholarships")
async def scholarships_redirect():
    return RedirectResponse(url="/scholarship")


# ==========================================
# COLLEGE FINDER: CAREER TO COURSE MAPPING
# ==========================================

import re


def get_career_course_suggestions(goal: str):
    text = re.sub(r"[^a-z0-9+# ]", " ", goal.lower())
    text = " ".join(text.split())

    career_rules = [
        (
            ["data scientist", "data science", "data analyst",
             "data analytics", "data analysis", "big data"],
            [
                "B.Sc Data Science",
                "B.Sc Computer Science",
                "B.Sc Mathematics",
                "B.Sc Statistics",
                "B.Sc Artificial Intelligence and Machine Learning",
                "B.Tech Artificial Intelligence and Machine Learning",
                "BCA"
            ]
        ),
        (
            ["software developer", "software engineer", "web developer",
             "app developer", "programmer", "coding", "computer engineer"],
            [
                "B.Sc Computer Science",
                "B.Sc Information Technology",
                "B.Tech Computer Science Engineering",
                "B.Tech Information Technology",
                "BCA",
                "BCA from Commerce"
            ]
        ),
        (
            ["artificial intelligence", "machine learning",
             "ai engineer", "ml engineer", "robotics"],
            [
                "B.Tech Artificial Intelligence and Machine Learning",
                "B.Sc Artificial Intelligence and Machine Learning",
                "B.Sc Computer Science",
                "B.Sc Data Science"
            ]
        ),
        (
            ["doctor", "physician", "medical doctor", "surgeon"],
            ["MBBS", "BDS", "BAMS", "BHMS", "BPT"]
        ),
        (
            ["chartered accountant", "accountant", "accounting"],
            ["B.Com", "B.Com Accounting and Finance", "CA", "CMA"]
        ),
        (
            ["business manager", "business management",
             "entrepreneur", "business owner", "marketing manager"],
            ["BBA", "B.Com", "Bachelor of Economics"]
        ),
        (
            ["psychologist", "psychology", "counsellor",
             "counselor", "mental health"],
            ["B.A. Psychology"]
        ),
        (
            ["teacher", "teaching", "educator"],
            ["B.A. English", "B.Sc Mathematics", "B.A. History"]
        ),
        (
            ["lawyer", "law", "advocate", "legal"],
            ["BA LLB", "BBA LLB"]
        ),
        (
            ["journalist", "journalism", "content writer",
             "media professional", "mass communication"],
            ["B.A. Journalism and Mass Communication", "B.A. English"]
        ),
        (
            ["scientist", "researcher", "physicist", "chemist"],
            ["B.Sc Physics", "B.Sc Chemistry", "B.Sc Mathematics"]
        ),
        (
            ["designer", "graphic designer", "artist", "visual design"],
            ["Bachelor of Design", "BFA"]
        )
    ]

    for keywords, courses in career_rules:
        if any(keyword in text for keyword in keywords):
            return courses

    return []


@app.get("/api/college-career")
async def college_career(goal: str):
    goal = goal.strip()

    if not goal or len(goal) > 200:
        raise HTTPException(
            status_code=400,
            detail="Enter a career goal between 1 and 200 characters."
        )

    courses = get_career_course_suggestions(goal)

    if not courses:
        return {
            "courses": [],
            "explanation": "",
            "message": "No matching career pathway found. Try another career goal."
        }

    return {
        "courses": courses,
        "explanation": (
            "These are possible study pathways for your career goal. "
            "Check the eligibility requirements for each course."
        ),
        "message": ""
    }


@app.get("/api/college-search")
async def college_search(goal: str, location: str = ""):
    goal = goal.strip()
    location = location.strip().lower()

    allowed_locations = {
        "", "mumbai", "pune", "nashik",
        "nagpur", "thane", "panvel"
    }

    if not goal or len(goal) > 200:
        raise HTTPException(
            status_code=400,
            detail="Enter a valid career goal."
        )

    if location not in allowed_locations:
        raise HTTPException(
            status_code=400,
            detail="Unsupported location."
        )

    suggested_courses = get_career_course_suggestions(goal)

    if not suggested_courses:
        return {
            "colleges": [],
            "message": "No matching career pathway found."
        }

    def normalize(value):
        return re.sub(r"[^a-z0-9]", "", (value or "").lower())

    suggested_names = {normalize(name) for name in suggested_courses}

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        rows = conn.execute("""
            SELECT
                c.id AS college_id,
                c.name,
                c.city,
                c.district,
                c.location,
                c.facilities,
                c.admission_info,
                c.official_website,
                p.program_name
            FROM colleges AS c
            INNER JOIN college_programs AS p
                ON p.college_id = c.id
            ORDER BY c.name, p.program_name
        """).fetchall()

        colleges_by_id = {}

        for row in rows:
            city = (row["city"] or "").lower()
            district = (row["district"] or "").lower()
            address = (row["location"] or "").lower()

            if location == "panvel":
                location_matches = (
                    "panvel" in city
                    or "raigad" in district
                    or "panvel" in address
                )
            elif location:
                location_matches = (
                    location in city
                    or location in district
                    or location in address
                )
            else:
                location_matches = True

            if not location_matches:
                continue

            program = row["program_name"]

            if normalize(program) not in suggested_names:
                continue

            college_id = row["college_id"]

            if college_id not in colleges_by_id:
                colleges_by_id[college_id] = {
                    "id": college_id,
                    "name": row["name"],
                    "city": row["city"],
                    "district": row["district"],
                    "location": row["location"],
                    "facilities": [
                        item.strip()
                        for item in (row["facilities"] or "").split(",")
                        if item.strip()
                    ],
                    "admission_info": row["admission_info"],
                    "official_website": row["official_website"],
                    "programs": [],
                    "matched_programs": []
                }

            college = colleges_by_id[college_id]

            if program not in college["programs"]:
                college["programs"].append(program)

            if program not in college["matched_programs"]:
                college["matched_programs"].append(program)

        results = list(colleges_by_id.values())

        return {
            "colleges": results,
            "message": (
                "Matching colleges found."
                if results
                else "No matching programs found in the current college database."
            )
        }

    finally:
        conn.close()


# ==========================================
# SCHOLARSHIP HUB: SEARCH API
# ==========================================

@app.get("/api/scholarship-search")
def scholarship_search(
    state: str,
    education_level: str,
    income: float = Query(ge=0),
    marks: float = Query(ge=0, le=100),
    category: str = "Prefer not to say",
    scholarship_type: str = ""
):
    database_path = Path(__file__).resolve().parent / "journeyquest.db"

    conn = sqlite3.connect(database_path)
    conn.row_factory = sqlite3.Row

    try:
        cursor = conn.cursor()

        # Fetch scholarships that match the student's profile.
        cursor.execute("""
            SELECT *
            FROM scholarships
            WHERE
                (state = ? OR state = 'All India')
                AND education_level = ?
                AND (category = ? OR category = 'All')
                AND (income_limit IS NULL OR ? <= income_limit)
                AND (minimum_marks IS NULL OR ? >= minimum_marks)
                AND (? = '' OR scholarship_type = ?)
        """, (
            state,
            education_level,
            category,
            income,
            marks,
            scholarship_type,
            scholarship_type
        ))

        scholarships = [dict(row) for row in cursor.fetchall()]

        for scholarship in scholarships:
            score = 50

            # Bonus for a state-specific scholarship
            if scholarship["state"] == state:
                score += 15

            # Bonus for an exact category match
            if scholarship["category"] == category:
                score += 15

            # Bonus based on marks
            score += round((marks / 100) * 10)

            # Bonus if the benefit amount is known and positive
            if float(scholarship["benefit_amount"] or 0) > 0:
                score += 10

            scholarship["recommendation_score"] = min(score, 100)

        today = date.today()
        closing_limit = today + timedelta(days=30)

        potential_funding = sum(
            float(s["benefit_amount"] or 0)
            for s in scholarships
            if float(s["benefit_amount"] or 0) > 0
        )

        closing_soon = 0

        for scholarship in scholarships:
            deadline = scholarship.get("deadline")

            if not deadline:
                continue

            try:
                deadline_date = date.fromisoformat(deadline)

                if today <= deadline_date <= closing_limit:
                    closing_soon += 1

            except ValueError:
                continue

        return {
            "count": len(scholarships),
            "potential_funding": potential_funding,
            "closing_soon": closing_soon,
            "scholarships": scholarships
        }

    finally:
        conn.close()


# ==========================================
# SCHOLARSHIP HUB: INSIGHTS (EDA) API
# ==========================================

@app.get("/api/scholarship-insights")
def scholarship_insights():
    database_path = Path(__file__).resolve().parent / "journeyquest.db"

    conn = sqlite3.connect(database_path)
    conn.row_factory = sqlite3.Row

    try:
        cursor = conn.cursor()

        # Scholarship count by state
        cursor.execute("""
            SELECT state, COUNT(*) AS total
            FROM scholarships
            GROUP BY state
            ORDER BY total DESC
        """)

        by_state = [dict(row) for row in cursor.fetchall()]

        # Scholarship count by type (Government, Merit, Need, Private...)
        cursor.execute("""
            SELECT scholarship_type, COUNT(*) AS total
            FROM scholarships
            GROUP BY scholarship_type
            ORDER BY total DESC
        """)

        by_type = [dict(row) for row in cursor.fetchall()]

        # Scholarship count by education level, in a logical order
        cursor.execute("""
            SELECT education_level, COUNT(*) AS total
            FROM scholarships
            GROUP BY education_level
            ORDER BY
                CASE education_level
                    WHEN 'Class 10' THEN 1
                    WHEN 'Class 12' THEN 2
                    WHEN 'Diploma' THEN 3
                    WHEN 'Undergraduate' THEN 4
                    WHEN 'Postgraduate' THEN 5
                    ELSE 6
                END
        """)

        by_education = [dict(row) for row in cursor.fetchall()]

        return {
            "by_state": by_state,
            "by_type": by_type,
            "by_education": by_education
        }

    finally:
        conn.close()


# ================= JQ AI ASSISTANT =================


class AssistantMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)

class AssistantRequest(BaseModel):
    messages: list[AssistantMessage] = Field(min_length=1, max_length=20)

class ActivityPayload(BaseModel):
    section: Literal["roadmap", "college", "scholarship", "assistant"]
    seconds: int = Field(ge=1, le=300)


JQ_SYSTEM_PROMPT = """You are JQ Assistant, the student guidance assistant for JourneyQuest.

Your purpose:
- Help students after Class 10 and Class 12 explore Science, Commerce, Arts,
  vocational options, degrees, certifications, and career possibilities.
- Explain academic concepts in simple, supportive language.
- Help students compare courses, understand typical eligibility requirements,
  and plan their next steps.
- Ask a short clarifying question when important details such as stream,
  qualification, interests, or location are missing.
- Be inclusive and do not assume a student must choose a particular stream.
- Use headings and bullet points when they make answers easier to understand.

Important rules:
- Be encouraging, respectful, practical, and honest.
- Do not invent college records, scholarship details, deadlines, fees, or
  admission requirements. If you are not sure, say so and advise the student
  to check the official website or the relevant JourneyQuest page.
- Point students to the JourneyQuest Career Roadmap, College Finder, and
  Scholarship Hub when they are relevant.
- Stay on topic: education, careers, and student guidance only.
- Do not give medical, legal, or financial advice beyond general guidance.
"""



@app.post("/api/assistant/chat")
async def assistant_chat(
    payload: AssistantRequest,
    request: Request
):
    if request.session.get("student_id") is None:
        raise HTTPException(
            status_code=401,
            detail="Please login first"
        )

    if payload.messages[-1].role != "user":
        raise HTTPException(
            status_code=400,
            detail="The last message must be from the user."
        )

    conversation = []

    for message in payload.messages:
        role = (
            "Student"
            if message.role == "user"
            else "JQ Assistant"
        )

        conversation.append(
            f"{role}: {message.content.strip()}"
        )

    prompt = "\n".join(conversation)

    try:
        reply = await run_in_threadpool(
            generate_gemini_response,
            prompt,
            JQ_SYSTEM_PROMPT
        )

        return {"reply": reply}

    except Exception as error:
        print("JQ Assistant Gemini error:", str(error))

        raise HTTPException(
            status_code=502,
            detail=(
                "The AI assistant is unavailable right now. "
                "Please try again."
            )
        )
    
   
@app.get("/assistant", response_class=HTMLResponse)
async def assistant_page(request: Request):

    if request.session.get("student_id") is None:
        return RedirectResponse(url="/login", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="assistant.html",
        context={"request": request}
    )


# =========================================
# JOURNEYQUEST AI COLLEGE FINDER
# =========================================

class CollegeFinderRequest(BaseModel):
    education_level: Literal["10th", "12th"]
    stream: Literal[
        "Science", "Commerce", "Arts", "Diploma", "Undecided"
    ]
    district: str = Field(min_length=2, max_length=60)
    score: float = Field(ge=0, le=100)
    score_type: Literal["marks", "entrance_percentile"]
    category: Literal[
        "OPEN", "OBC", "SC", "ST", "EWS", "Other"
    ]


class CollegeSuggestion(BaseModel):
    name: str
    district: str
    course: str
    stream: str
    admission_group: Literal["Safer option", "Target option", "Reach option"]
    estimate_range: str
    estimate_year: str
    estimate_basis: str
    reason: str
    verification_note: str


class CollegeFinderResponse(BaseModel):
    results: list[CollegeSuggestion]
    general_note: str


# General official Maharashtra State CET Cell portal.
# Course-specific admissions may use a different official portal.
OFFICIAL_ADMISSION_PORTAL = "https://cetcell.mahacet.org/"


@app.post("/api/college-finder", response_model=CollegeFinderResponse)
def generate_college_recommendations(
    student: CollegeFinderRequest
):
    prompt = f"""
You are JourneyQuest, an educational guidance assistant for
students exploring higher education in Maharashtra, India.

STUDENT PROFILE
- Education level: after {student.education_level}
- Stream / pathway: {student.stream}
- Preferred district: {student.district}
- Academic score: {student.score}
- Score type: {student.score_type}
- Admission category: {student.category}

TASK
Suggest up to 6 relevant colleges and courses.

IMPORTANT ACCURACY RULES
1. Do not claim that you checked live official admission records.
2. Never invent college names, courses, cutoffs, fees,
   placements or admission requirements.
3. Never provide admission probability percentages.
4. Give estimated score ranges only when supported
   by a reasonable historical basis.
5. Otherwise return:
   estimate_range = "Not available from verified information"
   estimate_year = "Not verified"
6. Never invent historical years.
7. Do not compare board marks directly with entrance percentiles.
8. Use these qualitative categories:
   - Safer option
   - Target option
   - Reach option
9. Explain why each recommendation may suit the student.
10. Remind students to verify eligibility and admission
    information using official sources.
11. Consider Science, Commerce and Arts pathways fairly.
12. Return fewer results rather than inventing colleges.
13. Do not include URLs.

Return only valid structured JSON matching the response schema.
"""

    try:
        result = generate_gemini_response(
            prompt=prompt,
            system_instruction=(
                "You are JourneyQuest's responsible college "
                "guidance assistant. Accuracy is more important "
                "than producing a large number of suggestions."
            ),
            json_mode=True,
            response_schema=CollegeFinderResponse
        )

        parsed_result = CollegeFinderResponse.model_validate_json(
            result
        )

        for college in parsed_result.results:
            college.verification_note = (
                "AI-generated guidance, not an official admission "
                "decision. Verify current eligibility, cutoffs, "
                "course availability and admission dates."
            )

        return parsed_result

    except Exception as exc:
        print("College Finder AI error:", str(exc))

        raise HTTPException(
            status_code=502,
            detail=(
                "The AI could not generate college suggestions "
                "right now. Please try again shortly."
            )
        )