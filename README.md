# PrepAI - AI Interview Preparation System

PrepAI is a production-ready, full-stack web application designed to help developers, engineers, and candidates prepare for professional job interviews. The system allows users to upload their resume, select a target job role (e.g., Python Developer, Java Developer, Full Stack Developer, AI/ML Engineer), and take interactive mock interviews customized by AI.

After completing a session, PrepAI evaluates candidate responses using the **Gemini AI API** to provide scoring, detailed strengths/weaknesses profiling, and actionable suggestions.

## 🚀 Key Features

1. **Authentication System**: Secure registration, login, logout, and session-guarded dashboard routing.
2. **Resume Parser**: PDF text extraction (using `pypdf`) and AI-powered skill profile extraction.
3. **Pre-Seeded Job Roles**: Pre-configured roles for Java, Python, Full Stack, and AI/ML positions.
4. **Dynamic AI Question Generator**: Generates customized Technical, HR/Behavioral, or Aptitude questions tailored to candidate skills and targeted job roles.
5. **Interactive Interview Interface**: Includes a responsive multi-card question view, progress tracker, and a 10-minute session countdown timer that auto-submits answers on expiry.
6. **Detailed AI Evaluation & Scoring**: Specific score rating (0–100) per question and overall, strengths/weaknesses profiling, and step-by-step suggestions.
7. **Interactive Dashboard**: Track metrics like average scores, total interviews, past attempt histories, and performance analytics using **Chart.js**.
8. **Export PDF Reports**: Generates formal, download-ready PDF assessment reports using **ReportLab**.
9. **Dark Mode UI**: Sleek, glassmorphic dark-theme default interface with light theme support.

---

## 🛠️ Technology Stack

* **Frontend**: Vanilla HTML5, CSS3 (variables, animations, glassmorphism, responsive grid), Vanilla JavaScript.
* **Backend**: Django (Python 3.13+)
* **Database**: SQLite3
* **AI Engine**: Google Gemini API (fallback mock generator enabled if API key is not configured)
* **Libraries**: `pypdf`, `reportlab`, `python-dotenv`, `requests`, `Chart.js`

---

## 📂 Project Directory Structure

```
AI_Interview_preparation_System/
├── manage.py
├── interview_prep/          # Django Project Configuration
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── users/                   # Auth & Session Management App
├── resume_parser/           # Resume PDF Parser & Tech Skill App
├── interviews/              # Question Generator & Session App
├── dashboard/               # Analytics & PDF Exporter App
├── templates/               # Base Global Templates
│   └── base.html
├── static/                  # Shared Styles & Client Scripts
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
├── media/                   # Uploaded Resume Files
├── requirements.txt         # Dependencies
├── .env.example             # Configuration Example
└── README.md
```

---

## 💻 Setup and Installation Instructions

Follow these steps to run PrepAI locally on your system:

### 1. Clone the repository and navigate to the project directory
```bash
git init
git add .
git commit -m "Initial commit of PrepAI Full Stack system"
```

### 2. Set up a virtual environment (optional but recommended)
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install requirements
```bash
pip install -r requirements.txt
```

### 4. Create and configure environment variables
Create a `.env` file in the root directory and define the following keys (see `.env.example`):
```env
SECRET_KEY=django-insecure-your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
GEMINI_API_KEY=your_actual_gemini_api_key_here
```
> 💡 *Note: If `GEMINI_API_KEY` is not provided or invalid, PrepAI will run in **Mock Demo Mode**. In Mock Mode, the application remains fully functional, generating realistic coding, HR, and aptitude mock questions and feedback, allowing users to test the entire flow instantly.*

### 5. Seed the database with target job roles
Run the seeding script to populate the initial job roles:
```bash
python seed_roles.py
```

### 6. Run migrations
```bash
python manage.py makemigrations resume_parser interviews
python manage.py migrate
```

### 7. Run the development server
```bash
python manage.py runserver
```

Open your browser and navigate to `http://127.0.0.1:8000/`.

---

## 🛡️ Verification and Testing

You can run automated tests or test manually:

* **Manual Walkthrough**:
  1. Register a new account.
  2. Navigate to **Upload Resume** and upload a PDF resume. Check extracted skills.
  3. Go to **Start Mock Interview**, select a Job Role (e.g. *Python Developer*) and select *Technical* or *HR*.
  4. Work through the 5 questions inside the interactive cards. Type your responses and submit.
  5. Check your score, review the Strengths, Weaknesses, and suggestions sections, and toggle individual question accordions to read AI feedback.
  6. Click **Export PDF Report** to download the ReportLab-generated document.
  7. Check your dashboard to view the attempts timeline chart and category averages bar chart.
