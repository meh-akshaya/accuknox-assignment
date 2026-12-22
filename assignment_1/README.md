# Assignment 1

Solutions for Problem Statement 1 (Questions 1–5). Questions 1–3 are runnable Python scripts in their own subfolders. Questions 4 and 5 point to existing files from my CyberSec RAG (`Cyberag`) project on GitHub.

## Overview

| Question | Topic | File / Write-up |
| --- | --- | --- |
| Question 1 | API Data Retrieval and Storage | [`q1_books_api/books_api.py`](q1_books_api/books_api.py) |
| Question 2 | Data Processing and Visualization | [`q2_student_scores/student_scores.py`](q2_student_scores/student_scores.py) |
| Question 3 | CSV Data Import to a Database | [`q3_csv_import/import_users.py`](q3_csv_import/import_users.py) |
| Question 4 | Most Complex Python Code | [`q4_complex_python.md`](q4_complex_python.md) |
| Question 5 | Most Complex Database Code | [`q5_complex_database.md`](q5_complex_database.md) |

## Setup (macOS / Linux)

From the repository root (requires **Python 3.10+**):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Question Details

### Question 1 – API Data Retrieval and Storage
- **File:** [`q1_books_api/books_api.py`](q1_books_api/books_api.py)
- **Description:** Prompts for a search keyword and number of books to fetch (default: `5`), requests data from the Open Library Search API, extracts title, author(s), and first publication year, stores records in a local SQLite database (`books.db`) without duplicates (using a unique index with `COALESCE` for missing years), and displays matching records along with total, oldest, and newest publication years.
- **Requires:** Internet access (`https://openlibrary.org/search.json`) and `requests`.
- **Run (from repo root):**
  ```bash
  python3 assignment_1/q1_books_api/books_api.py
  ```

### Question 2 – Data Processing and Visualization
- **File:** [`q2_student_scores/student_scores.py`](q2_student_scores/student_scores.py)
- **Sample output:** [`q2_student_scores/student_scores.png`](q2_student_scores/student_scores.png)
- **Description:** Fetches user names from JSONPlaceholder, generates simulated test scores locally between `0` and `100` (clearly labeled as simulated), calculates the average, highest, and lowest scores (handling ties), prints a terminal summary, and saves a labeled Matplotlib bar chart as `student_scores.png`.
- **Requires:** Internet access (`https://jsonplaceholder.typicode.com/users`), `requests`, and `matplotlib`.
- **Run (from repo root):**
  ```bash
  python3 assignment_1/q2_student_scores/student_scores.py
  ```

### Question 3 – CSV Data Import to a Database
- **File:** [`q3_csv_import/import_users.py`](q3_csv_import/import_users.py)
- **Input file:** [`q3_csv_import/users.csv`](q3_csv_import/users.csv)
- **Sample output:** [`q3_csv_import/rejected_users.csv`](q3_csv_import/rejected_users.csv)
- **Description:** Reads `users.csv` using `csv.DictReader`, requires `name` and `email` columns, trims whitespace, checks for empty fields and basic email format, lowercases valid emails, and inserts them into a local SQLite database (`users.db`) inside a single transaction with a case-insensitive unique index (`LOWER(email)`). Invalid rows are saved to `rejected_users.csv` with row number, original values, and rejection reason, and the script prints a summary and table of stored users.
- **Requires:** Standard library only (works offline).
- **Run (from repo root):**
  ```bash
  python3 assignment_1/q3_csv_import/import_users.py
  ```
  You can also pass a different CSV path to test error handling:
  ```bash
  python3 assignment_1/q3_csv_import/import_users.py missing.csv
  ```

### Question 4 – Most Complex Python Code
- **Write-up:** [`q4_complex_python.md`](q4_complex_python.md)
- **GitHub source:** https://github.com/meh-akshaya/Cyberag/blob/main/backend/app/rag/pipeline.py
- **Description:** RAG pipeline from my CyberSec RAG project covering conversation ownership checks, retrieval and reranking, prompt injection checks, secret redaction, citation verification, and normal/streaming responses.

### Question 5 – Most Complex Database Code
- **Write-up:** [`q5_complex_database.md`](q5_complex_database.md)
- **GitHub source:** https://github.com/meh-akshaya/Cyberag/blob/main/backend/app/rag/retriever.py
- **Supporting index definitions:** https://github.com/meh-akshaya/Cyberag/blob/main/backend/app/models/knowledge.py
- **Description:** PostgreSQL + `pgvector` hybrid retrieval from my CyberSec RAG project combining vector similarity search, full-text search, Reciprocal Rank Fusion, and SQL-level access-control filtering, backed by HNSW and GIN indexes in `backend/app/models/knowledge.py`.
