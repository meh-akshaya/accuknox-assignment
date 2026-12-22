"""
Assignment 1 - Question 3
User Data Import and Validation Tool.

Reads user records from users.csv, validates and normalizes names and emails,
stores valid users in a local SQLite database (users.db) inside a transaction
with case-insensitive duplicate prevention, exports invalid rows to
rejected_users.csv, and displays both stored users and a final summary.
"""

import csv
from pathlib import Path
import re
import sqlite3
import sys

# Default file paths relative to this script's directory.
BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CSV_PATH = BASE_DIR / "users.csv"
DB_PATH = BASE_DIR / "users.db"
REJECTED_CSV_PATH = BASE_DIR / "rejected_users.csv"

REQUIRED_COLUMNS = {"name", "email"}

# Basic email format check: local@domain.tld (no spaces, single '@', dot in domain).
EMAIL_PATTERN = re.compile(r"^[^@\s]+@(?:[^@\s.]+\.)+[^@\s.]{2,}$")


def read_users_csv(csv_path: Path) -> list[tuple[int, str, str]]:
    """Read raw (row_number, name, email) tuples from a CSV file using DictReader."""
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    try:
        # utf-8-sig safely handles an optional BOM header from spreadsheet exports.
        with csv_path.open(mode="r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames:
                raise ValueError("CSV file is empty or missing a header row.")

            # Strip whitespace from column headers so matching is resilient.
            cleaned_headers = [header.strip() for header in reader.fieldnames]
            missing_columns = sorted(REQUIRED_COLUMNS - set(cleaned_headers))
            if missing_columns:
                missing_text = ", ".join(missing_columns)
                raise ValueError(
                    f"CSV file is missing required column(s): {missing_text}"
                )

            reader.fieldnames = cleaned_headers

            # Row numbering starts at 2 because line 1 is the CSV header row.
            rows: list[tuple[int, str, str]] = []
            for row_number, row in enumerate(reader, start=2):
                original_name = row.get("name") or ""
                original_email = row.get("email") or ""
                rows.append((row_number, original_name, original_email))

            return rows
    except csv.Error as err:
        raise ValueError(f"Failed to parse CSV file: {err}") from err


def validate_users(
    raw_rows: list[tuple[int, str, str]],
) -> tuple[list[tuple[str, str]], list[dict]]:
    """Validate and normalize rows, separating valid users from rejected rows."""
    valid_users: list[tuple[str, str]] = []
    rejected_rows: list[dict] = []

    for row_number, original_name, original_email in raw_rows:
        name = original_name.strip()
        email = original_email.strip()

        reasons: list[str] = []
        if not name:
            reasons.append("Empty name")

        if not email:
            reasons.append("Empty email")
        elif not EMAIL_PATTERN.match(email):
            reasons.append("Invalid email format")

        if reasons:
            rejected_rows.append(
                {
                    "row_number": row_number,
                    "original_name": original_name,
                    "original_email": original_email,
                    "reason": "; ".join(reasons),
                }
            )
        else:
            # Normalize email to lowercase before storing in the database.
            valid_users.append((name, email.lower()))

    return valid_users, rejected_rows


def init_database(conn: sqlite3.Connection) -> None:
    """Create the users table and a case-insensitive unique index on email."""
    with conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL
            )
            """
        )
        # Enforce case-insensitive uniqueness at the database level as well.
        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email_unique
            ON users (LOWER(email))
            """
        )


def insert_users(
    conn: sqlite3.Connection, valid_users: list[tuple[str, str]]
) -> tuple[int, int]:
    """Insert valid users in a single transaction, skipping duplicates."""
    inserted = 0
    duplicates = 0

    # `with conn:` wraps all inserts in one atomic SQLite transaction.
    with conn:
        for name, email in valid_users:
            # Parameterized query (?) prevents SQL injection and escapes values safely.
            cursor = conn.execute(
                """
                INSERT OR IGNORE INTO users (name, email)
                VALUES (?, ?)
                """,
                (name, email),
            )
            if cursor.rowcount == 1:
                inserted += 1
            else:
                duplicates += 1

    return inserted, duplicates


def fetch_stored_users(conn: sqlite3.Connection) -> list[tuple[int, str, str]]:
    """Retrieve all stored users from SQLite using SELECT."""
    cursor = conn.execute(
        """
        SELECT id, name, email
        FROM users
        ORDER BY id ASC
        """
    )
    return cursor.fetchall()


def export_rejected_users(rejected_rows: list[dict], output_path: Path) -> None:
    """Write invalid CSV rows with row number, original values, and reason."""
    fieldnames = ["row_number", "original_name", "original_email", "reason"]
    with output_path.open(mode="w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rejected_rows)


def display_users_table(users: list[tuple[int, str, str]]) -> None:
    """Print stored users in a clean, readable terminal table."""
    if not users:
        print("\nStored Users (from users.db): No records found.")
        return

    id_w = max(len("ID"), *(len(str(u[0])) for u in users))
    name_w = max(len("Name"), *(len(u[1]) for u in users))
    email_w = max(len("Email"), *(len(u[2]) for u in users))

    separator = f"+-{'-' * id_w}-+-{'-' * name_w}-+-{'-' * email_w}-+"
    header = f"| {'ID':<{id_w}} | {'Name':<{name_w}} | {'Email':<{email_w}} |"

    print(f"\nStored Users (from {DB_PATH.name}):")
    print(separator)
    print(header)
    print(separator)
    for user_id, name, email in users:
        print(f"| {user_id:<{id_w}} | {name:<{name_w}} | {email:<{email_w}} |")
    print(separator)


def display_summary(
    processed: int, inserted: int, duplicates: int, rejected: int
) -> None:
    """Print the final import summary counts."""
    print("\nImport Summary:")
    print(f"- Processed rows:  {processed}")
    print(f"- Inserted rows:   {inserted}")
    print(f"- Duplicate rows:  {duplicates}")
    print(f"- Rejected rows:   {rejected}")


def main(csv_path: Path | None = None) -> int:
    """Coordinate reading, validating, storing, exporting, and reporting users."""
    target_csv = csv_path if csv_path is not None else DEFAULT_CSV_PATH
    print(f"Reading user records from: {target_csv.name}")

    try:
        raw_rows = read_users_csv(target_csv)
    except (FileNotFoundError, ValueError, OSError) as err:
        print(f"Input error: {err}")
        return 1

    valid_users, rejected_rows = validate_users(raw_rows)

    try:
        export_rejected_users(rejected_rows, REJECTED_CSV_PATH)
    except OSError as err:
        print(f"Error writing rejected rows file ({REJECTED_CSV_PATH.name}): {err}")
        return 1

    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        init_database(conn)
        inserted, duplicates = insert_users(conn, valid_users)
        stored_users = fetch_stored_users(conn)
    except sqlite3.Error as err:
        print(f"Database error: {err}")
        return 1
    finally:
        # Always close the connection, even when an error occurs.
        if conn is not None:
            conn.close()

    display_users_table(stored_users)
    display_summary(
        processed=len(raw_rows),
        inserted=inserted,
        duplicates=duplicates,
        rejected=len(rejected_rows),
    )
    print(f"\nRejected rows exported to: {REJECTED_CSV_PATH.name}")
    return 0


if __name__ == "__main__":
    cli_csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    raise SystemExit(main(cli_csv_path))
