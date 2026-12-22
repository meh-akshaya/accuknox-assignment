# AccuKnox Assignments

This repository contains my solutions for Assignments 1, 2, and 3, organized into separate folders.

## Structure

| Section | Folder | Contents |
| --- | --- | --- |
| **Assignment 1** | [`assignment_1/`](assignment_1/) | API + SQLite (Q1), data visualization (Q2), CSV import to SQLite (Q3), and links to my most complex Python (Q4) and database (Q5) code |
| **Assignment 2** | [`assignment_2/`](assignment_2/) | Self-rating (AI, ML, Deep Learning, LLM), LLM chatbot architecture, and vector databases |
| **Assignment 3** | [`assignment_3/`](assignment_3/) | Project I am proud of (CyberSec RAG) and 3 reasons it was challenging |

```text
accuknox-assignment/
├── README.md
├── requirements.txt
├── .gitignore
├── assignment_1/
│   ├── README.md
│   ├── q1_books_api/
│   │   └── books_api.py
│   ├── q2_student_scores/
│   │   ├── student_scores.py
│   │   └── student_scores.png
│   ├── q3_csv_import/
│   │   ├── import_users.py
│   │   ├── users.csv
│   │   └── rejected_users.csv
│   ├── q4_complex_python.md
│   └── q5_complex_database.md
├── assignment_2/
│   └── README.md
└── assignment_3/
    └── README.md
```

## Quick Setup (macOS / Linux)

Needed only for **Assignment 1 (Questions 1–3)**. Requires **Python 3.10+**.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Quick Run (Assignment 1)

```bash
# Question 1 – Open Library API & SQLite Book Explorer
python3 assignment_1/q1_books_api/books_api.py

# Question 2 – Student Test Scores & Bar Chart
python3 assignment_1/q2_student_scores/student_scores.py

# Question 3 – User CSV Import & Validation Tool
python3 assignment_1/q3_csv_import/import_users.py
```

See [`assignment_1/README.md`](assignment_1/README.md) for details on each question.

## Notes
- Generated SQLite databases (`books.db`, `users.db`), `.venv/`, and Python cache files are excluded via `.gitignore` and created automatically when the scripts run.
- No API keys or secrets are required to run Assignment 1 (Q1–Q3).
