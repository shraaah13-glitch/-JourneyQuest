import sqlite3

# =========================================
# CONNECT TO DATABASE
# =========================================

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "journeyquest.db"

conn = sqlite3.connect(DATABASE_PATH)

cursor = conn.cursor()


# =========================================
# STUDENTS TABLE
# =========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    student_id TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    education TEXT NOT NULL,
    password TEXT NOT NULL
)
""")


# =========================================
# TASKS TABLE
# =========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    title TEXT NOT NULL,
    completed INTEGER DEFAULT 0,
    FOREIGN KEY (student_id)
        REFERENCES students(student_id)
)
""")


# =========================================
# STREAMS TABLE
# =========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS streams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT
)
""")


# =========================================
# COURSES TABLE
# =========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT NOT NULL UNIQUE,

    degree TEXT,

    duration TEXT,

    description TEXT,

    eligibility TEXT,

    subjects TEXT,

    entrance_exams TEXT,

    career_options TEXT
)
""")


# =========================================
# COURSE-STREAM RELATION
# =========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS course_streams (
    course_id INTEGER NOT NULL,
    stream_id INTEGER NOT NULL,

    PRIMARY KEY (course_id, stream_id),

    FOREIGN KEY (course_id)
        REFERENCES courses(id),

    FOREIGN KEY (stream_id)
        REFERENCES streams(id)
)
""")


# =========================================
# ADD STREAMS
# =========================================

streams = [

    (
        "Science",
        "Explore scientific, technical, medical, computing and research pathways."
    ),

    (
        "Commerce",
        "Explore business, finance, accounting, management, computing and related pathways."
    ),

    (
        "Arts",
        "Explore humanities, social sciences, communication, design, law and related pathways."
    )
]


cursor.executemany(
    """
    INSERT OR IGNORE INTO streams
    (
        name,
        description
    )
    VALUES (?, ?)
    """,
    streams
)


# =========================================
# INITIAL COURSE CATALOGUE
# =========================================

courses = [

    # =====================================
    # SCIENCE / TECHNOLOGY
    # =====================================

    (
        "B.Tech Computer Science Engineering",
        "B.Tech / B.E.",
        "4 years",
        "Study computer systems, programming, software development and computing technologies.",
        "Typically requires 12th with Physics, Chemistry and Mathematics or equivalent requirements set by the institution.",
        "Programming, Data Structures, Algorithms, DBMS, Operating Systems, Computer Networks",
        "JEE Main / State or University Entrance Exams",
        "Software Developer, Software Engineer, System Engineer, Backend Developer"
    ),

    (
        "B.Tech Information Technology",
        "B.Tech / B.E.",
        "4 years",
        "Focus on information systems, software, networks and technology infrastructure.",
        "Typically requires 12th with Mathematics and relevant science subjects.",
        "Programming, Web Technology, DBMS, Networks, Software Engineering",
        "JEE Main / State or University Entrance Exams",
        "IT Engineer, Software Developer, System Administrator, IT Consultant"
    ),

    (
        "B.Tech Mechanical Engineering",
        "B.Tech / B.E.",
        "4 years",
        "Study machines, manufacturing, mechanics, thermodynamics and mechanical systems.",
        "Typically requires 12th with Physics, Chemistry and Mathematics.",
        "Engineering Mechanics, Thermodynamics, Manufacturing, CAD, Fluid Mechanics",
        "JEE Main / State or University Entrance Exams",
        "Mechanical Engineer, Design Engineer, Manufacturing Engineer"
    ),

    (
        "B.Tech Civil Engineering",
        "B.Tech / B.E.",
        "4 years",
        "Focus on construction, infrastructure, structural systems and environmental engineering.",
        "Typically requires 12th with Physics, Chemistry and Mathematics.",
        "Structural Engineering, Surveying, Construction, Geotechnical Engineering",
        "JEE Main / State or University Entrance Exams",
        "Civil Engineer, Structural Engineer, Site Engineer"
    ),

    (
        "B.Tech Electrical Engineering",
        "B.Tech / B.E.",
        "4 years",
        "Study electrical systems, power systems, electronics and electrical machines.",
        "Typically requires 12th with Physics, Chemistry and Mathematics.",
        "Electrical Machines, Power Systems, Control Systems, Circuits",
        "JEE Main / State or University Entrance Exams",
        "Electrical Engineer, Power Engineer, Control Engineer"
    ),

    (
        "B.Tech Electronics and Communication Engineering",
        "B.Tech / B.E.",
        "4 years",
        "Study electronics, communication systems, embedded systems and related technologies.",
        "Typically requires 12th with Physics, Chemistry and Mathematics.",
        "Digital Electronics, Signals, Communication, Microprocessors, Embedded Systems",
        "JEE Main / State or University Entrance Exams",
        "Electronics Engineer, Embedded Engineer, Network Engineer"
    ),

    (
        "B.Sc Computer Science",
        "B.Sc.",
        "3-4 years",
        "Study computing fundamentals, programming, algorithms and software systems.",
        "Eligibility varies by institution; Mathematics or computer-related subjects may be required by some institutions.",
        "Programming, Algorithms, DBMS, Operating Systems, Computer Networks",
        "University / College Admission",
        "Software Developer, Web Developer, System Analyst"
    ),

    (
        "B.Sc Information Technology",
        "B.Sc.",
        "3-4 years",
        "Study information technology, software applications, databases and networks.",
        "Eligibility varies by institution.",
        "Programming, DBMS, Networking, Web Development, Cybersecurity",
        "University / College Admission",
        "IT Analyst, Web Developer, Software Developer"
    ),

    (
        "BCA",
        "Bachelor of Computer Applications",
        "3 years",
        "An undergraduate computing course covering programming, applications and information technology.",
        "Eligibility varies by institution; some colleges accept students from multiple streams.",
        "Programming, DBMS, Web Development, Data Structures, Computer Networks",
        "University / College Admission",
        "Software Developer, Web Developer, Data Analyst, System Analyst"
    ),

    (
        "B.Sc Data Science",
        "B.Sc.",
        "3-4 years",
        "Study data analysis, statistics, programming and data-driven problem solving.",
        "Eligibility varies by institution; Mathematics requirements may apply.",
        "Statistics, Python, Data Analysis, Machine Learning, Databases",
        "University / College Admission",
        "Data Analyst, Data Scientist, BI Analyst"
    ),

    (
        "B.Tech Artificial Intelligence and Machine Learning",
        "B.Tech",
        "4 years",
        "Study artificial intelligence, machine learning, programming and intelligent systems.",
        "Typically requires 12th with Mathematics and relevant science subjects.",
        "Python, Machine Learning, Deep Learning, Statistics, Algorithms",
        "JEE Main / State or University Entrance Exams",
        "ML Engineer, AI Engineer, Data Scientist"
    ),

    (
        "B.Sc Physics",
        "B.Sc.",
        "3-4 years",
        "Study fundamental principles of matter, energy, motion and the physical universe.",
        "Typically requires 12th with relevant science subjects.",
        "Mechanics, Electromagnetism, Quantum Physics, Optics, Mathematics",
        "University / College Admission",
        "Research Assistant, Lab Technician, Scientific Analyst"
    ),

    (
        "B.Sc Chemistry",
        "B.Sc.",
        "3-4 years",
        "Study chemical substances, reactions, materials and laboratory science.",
        "Typically requires 12th with relevant science subjects.",
        "Organic Chemistry, Inorganic Chemistry, Physical Chemistry, Laboratory Work",
        "University / College Admission",
        "Chemist, Laboratory Analyst, Research Assistant"
    ),

    (
        "B.Sc Mathematics",
        "B.Sc.",
        "3-4 years",
        "Study mathematical theory, statistics, computation and analytical problem solving.",
        "Typically requires 12th with Mathematics.",
        "Calculus, Algebra, Statistics, Differential Equations, Numerical Methods",
        "University / College Admission",
        "Data Analyst, Statistician, Research Assistant"
    ),

    # =====================================
    # MEDICAL / HEALTH
    # =====================================

    (
        "MBBS",
        "Bachelor of Medicine and Bachelor of Surgery",
        "5.5 years approximately",
        "Professional undergraduate medical education leading toward medical practice subject to applicable requirements.",
        "Typically requires 12th with Physics, Chemistry and Biology and qualifying entrance requirements.",
        "Anatomy, Physiology, Biochemistry, Pharmacology, Pathology, Clinical Subjects",
        "NEET-UG",
        "Doctor / Medical Practitioner subject to applicable registration"
    ),

    (
        "BDS",
        "Bachelor of Dental Surgery",
        "5 years approximately",
        "Study dental health, oral diseases, diagnosis and dental treatment.",
        "Typically requires 12th with Physics, Chemistry and Biology and qualifying entrance requirements.",
        "Oral Anatomy, Dental Materials, Oral Pathology, Clinical Dentistry",
        "NEET-UG",
        "Dentist subject to applicable registration"
    ),

    (
        "BAMS",
        "Bachelor of Ayurvedic Medicine and Surgery",
        "5.5 years approximately",
        "Study Ayurveda along with relevant medical and clinical subjects.",
        "Typically requires relevant 12th science subjects and applicable admission requirements.",
        "Ayurveda, Anatomy, Physiology, Pharmacology, Clinical Subjects",
        "NEET-UG",
        "Ayurvedic Medical Practitioner subject to applicable registration"
    ),

    (
        "BHMS",
        "Bachelor of Homoeopathic Medicine and Surgery",
        "5.5 years approximately",
        "Study homoeopathic medicine and related medical sciences.",
        "Typically requires relevant 12th science subjects and applicable admission requirements.",
        "Anatomy, Physiology, Pathology, Homoeopathic Medicine",
        "NEET-UG",
        "Homoeopathic Medical Practitioner subject to applicable registration"
    ),

    (
        "BPT",
        "Bachelor of Physiotherapy",
        "4-4.5 years",
        "Study physical rehabilitation, movement, exercise therapy and physiotherapy.",
        "Eligibility varies by institution; science subjects are generally required.",
        "Anatomy, Physiology, Exercise Therapy, Rehabilitation",
        "University / State Admission",
        "Physiotherapist"
    ),

    # =====================================
    # COMMERCE
    # =====================================

    (
        "B.Com",
        "Bachelor of Commerce",
        "3-4 years",
        "Study accounting, finance, taxation, business and commerce.",
        "Typically requires 12th or equivalent; subject requirements vary by institution.",
        "Accounting, Economics, Finance, Taxation, Business Law",
        "University / College Admission",
        "Accountant, Financial Analyst, Banking Professional"
    ),

    (
        "B.Com Accounting and Finance",
        "B.Com",
        "3-4 years",
        "Focus on accounting, financial management and business finance.",
        "Typically requires 12th or equivalent.",
        "Financial Accounting, Cost Accounting, Taxation, Financial Management",
        "University / College Admission",
        "Accountant, Finance Executive, Financial Analyst"
    ),

    (
        "BBA",
        "Bachelor of Business Administration",
        "3-4 years",
        "Study business management, administration, marketing and organizational practices.",
        "Typically requires 12th or equivalent.",
        "Management, Marketing, Finance, HR, Business Communication",
        "University / College Admission",
        "Business Analyst, Marketing Executive, HR Executive"
    ),

    (
        "BCA from Commerce",
        "Bachelor of Computer Applications",
        "3 years",
        "A computing pathway that may be available to students from Commerce depending on institutional eligibility.",
        "Eligibility varies significantly by institution.",
        "Programming, DBMS, Web Development, Data Structures",
        "University / College Admission",
        "Software Developer, Data Analyst, IT Professional"
    ),

    (
        "CA",
        "Chartered Accountancy",
        "Varies by pathway",
        "Professional education in accounting, auditing, taxation, financial reporting and related areas.",
        "Entry requirements and stages are governed by the professional institute.",
        "Accounting, Law, Taxation, Auditing, Financial Reporting",
        "CA Foundation / applicable routes",
        "Chartered Accountant"
    ),

    (
        "CS",
        "Company Secretary",
        "Varies by pathway",
        "Professional pathway focused on corporate law, governance and compliance.",
        "Entry requirements and stages are governed by the professional institute.",
        "Company Law, Governance, Compliance, Tax and Economic Laws",
        "CS Foundation / Executive routes as applicable",
        "Company Secretary, Compliance Professional"
    ),

    (
        "CMA",
        "Cost and Management Accountancy",
        "Varies by pathway",
        "Professional pathway focused on cost accounting, management accounting and financial management.",
        "Entry requirements and stages are governed by the professional institute.",
        "Cost Accounting, Financial Management, Taxation, Business Laws",
        "CMA admission stages as applicable",
        "Cost Accountant, Management Accountant"
    ),

    (
        "Bachelor of Economics",
        "B.A. / B.Sc. Economics",
        "3-4 years",
        "Study economic theory, quantitative methods, markets and economic policy.",
        "Eligibility varies by institution; Mathematics may be required for some programs.",
        "Microeconomics, Macroeconomics, Statistics, Econometrics",
        "University / College Admission",
        "Economist, Economic Analyst, Research Assistant"
    ),

    # =====================================
    # ARTS / HUMANITIES
    # =====================================

    (
        "B.A. Psychology",
        "B.A.",
        "3-4 years",
        "Study human behaviour, cognition, development and psychological processes.",
        "Typically requires 12th or equivalent; specific requirements vary.",
        "Psychology, Research Methods, Social Psychology, Developmental Psychology",
        "University / College Admission",
        "Psychology Assistant, HR Professional, Research Assistant"
    ),

    (
        "B.A. English",
        "B.A.",
        "3-4 years",
        "Study literature, language, writing and critical analysis.",
        "Typically requires 12th or equivalent.",
        "Literature, Writing, Linguistics, Communication",
        "University / College Admission",
        "Content Writer, Editor, Teacher, Communications Professional"
    ),

    (
        "B.A. Sociology",
        "B.A.",
        "3-4 years",
        "Study society, social institutions, culture and human relationships.",
        "Typically requires 12th or equivalent.",
        "Sociology, Social Research, Social Theory, Social Institutions",
        "University / College Admission",
        "Research Assistant, Social Researcher, NGO Professional"
    ),

    (
        "B.A. Political Science",
        "B.A.",
        "3-4 years",
        "Study political systems, governance, public institutions and political thought.",
        "Typically requires 12th or equivalent.",
        "Political Theory, Indian Government, International Relations, Public Administration",
        "University / College Admission",
        "Policy Research Assistant, Political Researcher, Civil Services Aspirant"
    ),

    (
        "B.A. History",
        "B.A.",
        "3-4 years",
        "Study historical events, societies, cultures and historical interpretation.",
        "Typically requires 12th or equivalent.",
        "Ancient History, Medieval History, Modern History, Historical Methods",
        "University / College Admission",
        "Research Assistant, Historian, Museum Professional"
    ),

    (
        "B.A. Journalism and Mass Communication",
        "B.A. / BJMC",
        "3-4 years",
        "Study journalism, media, communication, reporting and digital content.",
        "Typically requires 12th or equivalent.",
        "Reporting, Media Studies, Digital Media, Public Relations",
        "University / College Admission",
        "Journalist, Content Creator, Media Planner, PR Professional"
    ),

    (
        "Bachelor of Design",
        "B.Des.",
        "4 years",
        "Study visual design, product design, user experience and creative problem solving.",
        "Eligibility varies by institution and specialization.",
        "Design Fundamentals, UX/UI, Product Design, Visual Communication",
        "Institution-specific entrance exams / admission",
        "UI/UX Designer, Product Designer, Graphic Designer"
    ),

    (
        "BFA",
        "Bachelor of Fine Arts",
        "3-4 years",
        "Study visual arts, creative practice and artistic techniques.",
        "Eligibility varies by institution.",
        "Drawing, Painting, Sculpture, Applied Arts, Art History",
        "University / College Admission",
        "Artist, Illustrator, Art Teacher, Designer"
    ),

    (
        "BA LLB",
        "Integrated Law Degree",
        "5 years",
        "Combine legal education with humanities and social science subjects.",
        "Typically requires 12th or equivalent and applicable admission requirements.",
        "Constitutional Law, Criminal Law, Contract Law, Political Science, History",
        "CLAT / University or State admission routes",
        "Lawyer subject to applicable requirements, Legal Advisor"
    ),

    (
        "BBA LLB",
        "Integrated Law Degree",
        "5 years",
        "Combine business administration with legal education.",
        "Typically requires 12th or equivalent and applicable admission requirements.",
        "Business Management, Corporate Law, Contract Law, Economics",
        "CLAT / University or State admission routes",
        "Corporate Legal Professional, Legal Advisor"
    ),

    (
        "Bachelor of Social Work",
        "BSW",
        "3-4 years",
        "Study social welfare, community development and social work practice.",
        "Typically requires 12th or equivalent.",
        "Social Work Methods, Community Development, Sociology, Psychology",
        "University / College Admission",
        "Social Worker, Community Development Professional, NGO Professional"
    )
]


# =========================================
# INSERT COURSES
# =========================================

cursor.executemany(
    """
    INSERT OR IGNORE INTO courses
    (
        name,
        degree,
        duration,
        description,
        eligibility,
        subjects,
        entrance_exams,
        career_options
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """,
    courses
)


# =========================================
# CONNECT COURSES TO STREAMS
# =========================================

# Get stream IDs

cursor.execute(
    "SELECT id, name FROM streams"
)

stream_ids = {
    row[1]: row[0]
    for row in cursor.fetchall()
}


# Courses that can be explored from Science

science_courses = [
    "B.Tech Computer Science Engineering",
    "B.Tech Information Technology",
    "B.Tech Mechanical Engineering",
    "B.Tech Civil Engineering",
    "B.Tech Electrical Engineering",
    "B.Tech Electronics and Communication Engineering",
    "B.Sc Computer Science",
    "B.Sc Information Technology",
    "BCA",
    "B.Sc Data Science",
    "B.Tech Artificial Intelligence and Machine Learning",
    "B.Sc Physics",
    "B.Sc Chemistry",
    "B.Sc Mathematics",
    "MBBS",
    "BDS",
    "BAMS",
    "BHMS",
    "BPT"
]


# Courses that can be explored from Commerce

commerce_courses = [
    "B.Com",
    "B.Com Accounting and Finance",
    "BBA",
    "BCA from Commerce",
    "CA",
    "CS",
    "CMA",
    "Bachelor of Economics"
]


# Courses that can be explored from Arts

arts_courses = [
    "BCA from Commerce",
    "Bachelor of Economics",
    "B.A. Psychology",
    "B.A. English",
    "B.A. Sociology",
    "B.A. Political Science",
    "B.A. History",
    "B.A. Journalism and Mass Communication",
    "Bachelor of Design",
    "BFA",
    "BA LLB",
    "BBA LLB",
    "Bachelor of Social Work"
]


# =========================================
# CREATE COURSE-STREAM LINKS
# =========================================

def connect_courses(course_names, stream_name):

    stream_id = stream_ids[stream_name]

    for course_name in course_names:

        cursor.execute(
            """
            SELECT id
            FROM courses
            WHERE name = ?
            """,
            (course_name,)
        )

        course = cursor.fetchone()

        if course:

            cursor.execute(
                """
                INSERT OR IGNORE INTO course_streams
                (
                    course_id,
                    stream_id
                )
                VALUES (?, ?)
                """,
                (
                    course[0],
                    stream_id
                )
            )


connect_courses(
    science_courses,
    "Science"
)

connect_courses(
    commerce_courses,
    "Commerce"
)

connect_courses(
    arts_courses,
    "Arts"
)

# =====================================================
# CERTIFICATIONS TABLE
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS certifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    course_id INTEGER NOT NULL,

    name TEXT NOT NULL,

    provider TEXT NOT NULL,

    description TEXT,

    skills TEXT,

    level TEXT,

    duration TEXT,

    official_link TEXT,

    FOREIGN KEY (course_id)
        REFERENCES courses(id)
)
""")


# ==========================================
# COLLEGE FINDER TABLES
# Safe to run without deleting existing data
# ==========================================

cursor.execute("""
    CREATE TABLE IF NOT EXISTS colleges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        city TEXT NOT NULL,
        district TEXT NOT NULL,
        location TEXT NOT NULL,
        facilities TEXT NOT NULL DEFAULT '',
        admission_info TEXT NOT NULL DEFAULT '',
        official_website TEXT NOT NULL
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS college_programs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        college_id INTEGER NOT NULL,
        program_name TEXT NOT NULL,
        FOREIGN KEY (college_id)
            REFERENCES colleges(id),
        UNIQUE (college_id, program_name)
    )
""")


# ==========================================
# VERIFIED STARTER COLLEGE DATA
# Program listings should be rechecked against
# official college sources as the dataset grows.
# ==========================================

starter_colleges = [

    (
        "Pillai College of Arts, Commerce and Science",
        "New Panvel",
        "Raigad",
        "New Panvel, Raigad, Maharashtra",
        "Library, computer laboratories, conference facilities",
        "Check the official college website for current eligibility, dates and admission procedures.",
        "https://www.pcacs.ac.in/",
        [
            "B.Sc. Computer Science",
            "B.Sc. Information Technology",
            "B.Sc. Artificial Intelligence and Machine Learning",
            "B.Sc. Computational Science",
            "B.Sc. Economics and Analytics",
            "B.Com.",
            "B.A. Multimedia and Mass Communication"
        ]
    ),

    (
        "Fergusson College",
        "Pune",
        "Pune",
        "F.C. Road, Pune, Maharashtra",
        "Library, laboratories, research facilities",
        "Check the official college website for current eligibility, dates and admission procedures.",
        "https://fergusson.edu/",
        [
            "B.Sc. Computer Science",
            "B.Sc. Data Science",
            "B.Sc. Statistics",
            "B.Sc. Mathematics"
        ]
    )
]


# =========================================
# SAVE CHANGES
# =========================================

conn.commit()


# =========================================
# CLOSE DATABASE
# =========================================

conn.close()


print(
    "JourneyQuest database and roadmap catalogue created successfully!"
)