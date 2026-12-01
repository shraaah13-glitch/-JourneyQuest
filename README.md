# 🎓 JourneyQuest – Student Guidance and Career Planning Platform

**JourneyQuest (JQ)** is a web-based student guidance platform designed to help students explore academic opportunities, discover career pathways, find suitable colleges, and identify scholarship opportunities.

The platform brings multiple educational resources together in one place, making the process of academic and career exploration easier and more accessible.

---

## ✨ Key Features

### 1. 🎯 Career Roadmap
- Explore different career pathways.
- Discover courses based on academic streams.
- View course details, eligibility, subjects, and career opportunities.
- Explore relevant certifications.

### 2. 🏫 College Finder
- Search for colleges based on career interests.
- Get course suggestions based on career goals.
- Filter college results by location.
- AI-powered college recommendations using Google Gemini.

### 3. 🎓 Scholarship Hub
- Search scholarships based on state, education level, family income, academic marks, and category.
- View scholarship benefits and eligibility information.
- Explore funding distribution insights.
- Identify upcoming scholarship deadlines.

### 4. 💬 Student Corner
- Common chat room for students.
- Real-time communication using WebSockets.
- Share ideas and interact with fellow students.

### 5. 🤖 JQ AI Assistant
- AI-powered educational guidance.
- Helps students explore academic options and career possibilities.
- Provides information about courses and educational pathways.
- Powered by Google Gemini API.

### 6. 📊 Student Dashboard
- Personalized dashboard after login.
- Quick access to JourneyQuest modules.
- Student activity tracking integration.

### 7. 🔐 Student Authentication
- Student registration and login.
- Password hashing using bcrypt.
- Session-based authentication.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | Backend framework |
| HTML5 | Webpage structure |
| CSS3 | Styling and layout |
| JavaScript | Frontend functionality |
| SQLite | Database management |
| Jinja2 | HTML templating |
| WebSockets | Real-time student chat |
| Google Gemini API | AI-powered guidance |
| Pydantic | Data validation |
| Uvicorn | Application server |

---

## 📁 Project Structure

```text
JourneyQuest/
│
├── app.py
├── journeyquest.db
├── college_data.json
├── .env
├── .gitignore
├── README.md
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── dashboard.html
│   ├── roadmap.html
│   ├── college.html
│   ├── scholarship.html
│   ├── student_corner.html
│   └── assistant.html
│
└── static/
    ├── css/
    ├── js/
    └── images/
```

## 🗄️ Database

JourneyQuest uses SQLite for storing application information.

The database manages information related to:

- Student accounts
- Student tasks
- Colleges and academic programs
- Courses and certifications
- Scholarships
- Student Corner chat messages

The database tables are initialized when the FastAPI application starts.

---

## 🤖 AI Integration

JourneyQuest integrates the Google Gemini API for AI-powered educational assistance.

The AI integration supports:

- JQ AI Assistant
- AI-powered College Finder recommendations

The API key is configured through environment variables using the `.env` file.

---

## 🔒 Security Features

- Password hashing using bcrypt.
- Session-based student authentication.
- Backend validation using Pydantic.
- Student-specific task access.
- Environment-based API key configuration.

---

## 🚀 Future Enhancements

- Improved student activity analytics.
- More comprehensive scholarship datasets.
- Advanced scholarship eligibility matching.
- Expanded college database.
- Additional career pathways.
- Improved AI-powered personalization.
- Enhanced student interaction features.

---

## 🎯 Project Objective

The primary objective of JourneyQuest is to provide students with a centralized digital platform for academic exploration, college discovery, scholarship searching, career planning, and educational guidance.

---

## 👩‍💻 Developer

**Developed individually as an academic project.**

**Project Name:** JourneyQuest  
**Domain:** Web Development / Educational Technology  
**Backend:** Python – FastAPI  
**Database:** SQLite

---

⭐ If you find this project useful, consider giving the repository a star!
