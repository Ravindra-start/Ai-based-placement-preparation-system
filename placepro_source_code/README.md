# AI-Based Placement Preparation and Career Recommendation System

**PlacePro** — A final-year academic project (CSD) that guides students through every
stage of campus placement preparation using rule-based AI, NLP skill extraction,
and retrieval-based question answering.

**Team:**
- U. Ravindra
- S. Muneeswar

**Institution:** Vel Tech Rangarajan Dr. Sagunthala R&D Institute of Science and Technology

---

## Project Purpose

PlacePro provides final-year students with a single unified platform for:

- Building and analysing a resume
- Receiving job role recommendations based on detected skills
- Identifying skill gaps for a chosen role
- Taking placement-preparation assessments
- Receiving a personalised study plan combining skill gaps and assessment performance
- Asking placement-preparation questions through a knowledge-grounded chatbot

---

## Technology Stack

| Layer       | Technology                                   |
|-------------|----------------------------------------------|
| Frontend    | HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons  |
| Backend     | Python 3.9, Flask 3.x                        |
| Database    | MySQL / MariaDB (PyMySQL — direct queries)   |
| Auth        | Werkzeug PBKDF2-SHA256 password hashing, Flask sessions |
| NLP         | Python `re` — keyword matching for skill extraction |
| Retrieval   | TF-IDF cosine similarity (Python `math`, `re`, `collections`) |
| Config      | python-dotenv                                |

> **No external AI APIs are used.** All logic is local, rule-based, and explainable.

---

## System Workflow

```
Register / Login
      ↓
Complete Student Profile
      ↓
Resume Builder (create / edit resume)
      ↓
Resume Analyzer (extract skills via keyword matching)
      ↓
Job Recommendations (rule-based skill match %)
      ↓
Select Target Role → Skill Gap Analysis
      ↓
Placement Assessment (MCQ — 4 categories)
      ↓
Score + Topic-wise Performance + Weak Topics
      ↓
Personalised Preparation Plan (rule-based priorities)
      ↓
Placement Assistant Chatbot (TF-IDF retrieval + template generation)
```

---

## Project Structure

```
project/
│
├── app.py                        # Application factory + entry point
├── config.py                     # Environment-based configuration
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variable template
├── .gitignore
├── README.md
│
├── routes/
│   ├── auth_routes.py            # /login  /register  /logout
│   ├── profile_routes.py         # /profile  /profile/edit
│   ├── dashboard_routes.py       # /dashboard
│   ├── resume_routes.py          # /resume  /resume/preview
│   ├── analyze_routes.py         # /resume-analyze  /recommendations  /skill-gap/<id>
│   ├── assessment_routes.py      # /assessments  /take/<cat>  /result/<id>  /history
│   ├── preparation_routes.py     # /preparation  /set-target-role
│   ├── chatbot_routes.py         # /chatbot  /chatbot/ask
│   └── placeholder_routes.py    # /performance  /settings (coming soon)
│
├── models/
│   ├── user_model.py             # users table CRUD
│   ├── profile_model.py          # student_profiles table CRUD
│   ├── resume_model.py           # resumes table CRUD
│   ├── assessment_model.py       # questions, attempts, responses tables
│   ├── preparation_model.py      # target_role_selections table
│   └── chatbot_model.py          # knowledge_base, chat_history tables
│
├── services/
│   ├── resume_analyzer_service.py    # Skill extraction via keyword matching
│   ├── recommendation_service.py     # Job match % + skill gap computation
│   ├── assessment_service.py         # Question retrieval, scoring, topic analysis
│   ├── personalization_service.py    # Rule-based preparation plan generation
│   └── rag_service.py               # TF-IDF retrieval + template-based answer generation
│
├── utils/
│   ├── db.py                     # PyMySQL connection helper
│   ├── auth.py                   # login_required decorator, session helpers
│   └── validators.py             # Email, password, string validators
│
├── templates/
│   ├── base.html                 # Shared layout with sidebar navigation
│   ├── login.html / register.html
│   ├── dashboard.html
│   ├── profile.html / profile_edit.html
│   ├── resume_builder.html / resume_preview.html
│   ├── resume_analyze.html
│   ├── recommendations.html / skill_gap.html
│   ├── assessment_list.html / take_assessment.html / assessment_result.html
│   ├── assessment_history.html
│   ├── preparation.html
│   ├── chatbot.html
│   ├── placeholder.html
│   └── errors/ (404.html, 500.html, 403.html)
│
├── static/
│   ├── css/style.css             # Custom styles (dark sidebar, card layout)
│   └── js/main.js                # Mobile sidebar toggle, alert dismissal, active links
│
├── database/
│   ├── schema.sql                # Phase 0–3 tables (users, profiles, resumes, roles, skills)
│   ├── phase4_schema.sql         # Phase 4 tables (questions, assessment_attempts, student_responses)
│   ├── phase5_schema.sql         # Phase 5 table (target_role_selections)
│   └── phase6_schema.sql         # Phase 6 tables (knowledge_base, chat_history)
│
└── tests/
    ├── test_phase0.py            # Auth, profile, session, error page tests
    ├── test_phase2.py            # Resume builder tests
    ├── test_phase3.py            # Resume analyzer, recommendations, skill gap tests
    ├── test_phase4.py            # Assessment tests
    ├── test_phase5.py            # Personalised preparation tests
    └── test_phase6.py            # RAG chatbot tests
```

---

## Database Tables

| Table                    | Phase | Purpose                                          |
|--------------------------|-------|--------------------------------------------------|
| `users`                  | 0     | Student accounts (email, hashed password)        |
| `student_profiles`       | 0     | Student details (name, branch, CGPA, skills)     |
| `resumes`                | 2     | Student resume content (JSON-structured text)    |
| `job_roles`              | 3     | Predefined job roles and required skills         |
| `role_skills`            | 3     | Skills required per job role (many-to-many)      |
| `questions`              | 4     | MCQ question bank (category, topic, options, answer) |
| `assessment_attempts`    | 4     | Assessment attempt records (score, date)         |
| `student_responses`      | 4     | Per-question response and correctness            |
| `target_role_selections` | 5     | Student's chosen target job role                 |
| `knowledge_base`         | 6     | Curated placement knowledge documents            |
| `chat_history`           | 6     | Chatbot conversation log                         |

---

## MySQL Setup

This project was developed with **XAMPP MariaDB 10.4** running locally.

### 1. Create the database and apply schemas

```bash
# Apply all schemas in order
mysql -u root -p < database/schema.sql
mysql -u root -p placement_db < database/phase4_schema.sql
mysql -u root -p placement_db < database/phase5_schema.sql
mysql -u root -p placement_db < database/phase6_schema.sql
```

### 2. Grant access

```sql
CREATE USER 'placement_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON placement_db.* TO 'placement_user'@'localhost';
FLUSH PRIVILEGES;
```

---

## Environment Configuration

```bash
cp .env.example .env
```

Edit `.env`:

```
FLASK_SECRET_KEY=replace-with-a-long-random-string
FLASK_ENV=development
FLASK_DEBUG=1

MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_DATABASE=placement_db
MYSQL_USER=your_mysql_username
MYSQL_PASSWORD=your_mysql_password
```

> **Never commit `.env` to Git.** It is already listed in `.gitignore`.

---

## Python Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate          # macOS / Linux
venv\Scripts\activate             # Windows

pip install -r requirements.txt
```

---

## Running the Application

```bash
source venv/bin/activate
python app.py
```

The application starts at: **http://127.0.0.1:5001**

> Note: Port 5001 is used (macOS AirPlay Receiver occupies 5000 by default).

---

## Running Tests

> Requires a running MySQL instance with all schemas applied and `.env` configured.

```bash
# Run all test suites
python tests/test_phase0.py
python tests/test_phase2.py
python tests/test_phase3.py
python tests/test_phase4.py
python tests/test_phase5.py
python tests/test_phase6.py
```

Expected: **105 tests — all passing**.

---

## Implemented Features — All Phases

### Phase 0 — Foundation
| Feature | Status |
|---|---|
| User Registration | ✅ |
| User Login / Logout | ✅ |
| Session Management | ✅ |
| Student Profile (view / edit) | ✅ |
| Profile Completion % | ✅ |
| Dashboard | ✅ |
| Responsive Sidebar | ✅ |
| Error Pages (404 / 500 / 403) | ✅ |
| Security (PBKDF2-SHA256 hashing, parameterised queries) | ✅ |

### Phase 1 — Student Profile / Auth
Merged with Phase 0 above. Full CRUD profile with branch, CGPA, skills, LinkedIn.

### Phase 2 — Resume Builder
| Feature | Status |
|---|---|
| Resume form (education, experience, skills, projects) | ✅ |
| Resume save and update | ✅ |
| Resume preview (read-only formatted view) | ✅ |

### Phase 3 — Resume Analyzer + Job Recommendations + Skill Gap
| Feature | Status |
|---|---|
| Skill extraction from resume text (keyword matching) | ✅ |
| Job role match % for all predefined roles | ✅ |
| Skill gap for a selected role | ✅ |
| "Select this role as target" button | ✅ |

### Phase 4 — Placement Assessments
| Feature | Status |
|---|---|
| Assessment categories (Quantitative, Logical, Verbal, Technical) | ✅ |
| MCQ test with 10 questions per category | ✅ |
| Score calculation | ✅ |
| Correct / incorrect answer review | ✅ |
| Topic-wise performance | ✅ |
| Weak topic identification | ✅ |
| Assessment history | ✅ |

### Phase 5 — Personalised Preparation
| Feature | Status |
|---|---|
| Target role selection | ✅ |
| Rule-based priority plan (HIGH / MEDIUM / LOW) | ✅ |
| Combines skill gaps + weak assessment topics | ✅ |
| Resource recommendations per topic | ✅ |

### Phase 6 — Placement Chatbot (RAG)
| Feature | Status |
|---|---|
| Curated placement knowledge base (12 documents) | ✅ |
| TF-IDF cosine similarity retrieval | ✅ |
| Template-based grounded answer generation | ✅ |
| Source document display | ✅ |
| Chat history | ✅ |

> **Implementation note:** Phase 6 uses TF-IDF retrieval + template-based grounded generation
> from retrieved document chunks. It does **not** use an external LLM API.
> This is accurately described as a retrieval-augmented template generation system,
> not a full generative LLM chatbot.

---

## AI / ML Techniques Used

| Module | Technique | Type |
|---|---|---|
| Skill Extraction | Keyword/regex matching against skill dictionary | Rule-based NLP |
| Job Recommendations | Skill overlap % (Jaccard-style matching) | Rule-based |
| Skill Gap | Set difference (required − detected skills) | Rule-based |
| Assessment Scoring | Exact answer matching | Deterministic |
| Personalisation | Priority rule engine (HIGH/MEDIUM/LOW) | Rule-based |
| Chatbot Retrieval | TF-IDF cosine similarity | Unsupervised NLP |
| Chatbot Generation | Sentence extraction from retrieved chunks | Template-based |

No fabricated ML accuracy metrics are claimed. All logic is transparent and explainable.

---

## Assessment Categories and Topics

| Category | Topics |
|---|---|
| Quantitative Aptitude | Percentage, Profit & Loss, Ratio, Time & Work, Time-Speed-Distance |
| Logical Reasoning | Number Series, Coding-Decoding, Analogy, Logical Sequence |
| Verbal Ability | Grammar, Vocabulary, Sentence Correction, Reading/Comprehension |
| Technical | Java, OOP, SQL, Data Structures, HTML/CSS |

---

## Knowledge Base Topics (Chatbot)

- Java Fundamentals
- Object-Oriented Programming (OOP)
- SQL and Databases
- Data Structures
- Quantitative Aptitude Preparation
- Logical Reasoning Preparation
- Verbal Ability Preparation
- Resume Preparation
- Technical Interview Preparation
- HR Interview Preparation
- Placement Strategy
- Coding Interview Preparation

---

## Security Notes

- Passwords hashed with Werkzeug `pbkdf2:sha256` (Python 3.9 compatible).
- All database queries use parameterised statements (no string interpolation).
- Login-protected routes use `@login_required` decorator.
- Session cookies: `HttpOnly`, `SameSite` protection.
- Sensitive credentials stored in `.env` only (not committed to Git).

---

## Known Limitations

1. **Skill extraction** uses keyword matching, not NLP parsing — context-unaware.
2. **Job recommendations** are based on predefined role-skill lists, not live job APIs.
3. **Chatbot** uses TF-IDF + template generation, not a generative LLM — answers are derived from the fixed knowledge base.
4. **No live data** — all roles, skills, and questions are predefined for academic scope.
5. **Single-user sessions** — no multi-tenancy or admin panel.
6. **Performance Analytics** sidebar page is marked "Coming Soon" — not implemented in scope.

---

## Paper / Viva Preparation

For the IEEE paper submission or viva presentation, collect:

| Screenshot / Output | Where to get it |
|---|---|
| Dashboard (logged in) | `/dashboard` |
| Resume Builder | `/resume` |
| Resume Analyzer | `/resume-analyze` |
| Job Recommendations | `/recommendations` |
| Skill Gap for a role | `/skill-gap/<role_id>` |
| Assessment test | `/assessment/take/<category>` |
| Assessment result | `/assessment/result/<attempt_id>` |
| Assessment history | `/assessment/history` |
| Personalised Prep | `/preparation` |
| Chatbot conversation | `/chatbot` |
| Test run output | `python tests/test_phaseX.py` |

---

*This project is developed for academic purposes as a final-year CSD project.*
*All code, logic, and content are original work of the team.*
