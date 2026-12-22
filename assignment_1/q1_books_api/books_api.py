"""
Assignment 1 - Question 1 (Book Explorer)
Prompt the user for a search keyword and result limit (default: 5),
fetch matching book records from the Open Library API,
store them in a local SQLite database (books.db) without duplicates,
retrieve matching records using SQL SELECT, and display a clean table plus summary.
"""

from pathlib import Path
import sqlite3
import requests

# Constants for the API endpoint, defaults, request timeout, and database file path.
API_BASE_URL = "https://openlibrary.org/search.json"
DEFAULT_LIMIT = 5
MAX_LIMIT = 100
REQUEST_TIMEOUT_SECONDS = 15
DB_PATH = Path(__file__).resolve().parent / "books.db"


def get_user_search_options() -> tuple[str, int]:
    """Prompt the user for a search keyword and how many books to retrieve."""
    while True:
        query = input("Enter a search keyword (e.g., python, django, rust): ").strip()
        if query:
            break
        print("Search keyword cannot be empty. Please try again.")

    while True:
        raw_limit = input(
            f"Enter number of books to retrieve [default: {DEFAULT_LIMIT}]: "
        ).strip()
        if not raw_limit:
            limit = DEFAULT_LIMIT
            break
        try:
            limit = int(raw_limit)
        except ValueError:
            print("Please enter a valid whole number.")
            continue

        if 1 <= limit <= MAX_LIMIT:
            break
        print(f"Please enter a number between 1 and {MAX_LIMIT}.")

    return query, limit


def fetch_books(query: str, limit: int = DEFAULT_LIMIT) -> list[dict]:
    """Fetch raw book records from the Open Library API for a search query."""
    # Open Library recommends identifying clients with a descriptive User-Agent.
    headers = {"User-Agent": "AccuKnoxAssignment/1.0 (Python Book Explorer)"}
    # Passing params lets requests safely URL-encode spaces and special characters.
    params = {"q": query, "limit": limit}

    try:
        response = requests.get(
            API_BASE_URL,
            params=params,
            headers=headers,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        # Raise an HTTPError for bad HTTP status codes (4xx / 5xx).
        response.raise_for_status()
        payload = response.json()
    except requests.exceptions.Timeout as err:
        raise RuntimeError(
            f"API request timed out after {REQUEST_TIMEOUT_SECONDS} seconds."
        ) from err
    except requests.exceptions.ConnectionError as err:
        raise RuntimeError(
            "Network error: could not connect to the Open Library API."
        ) from err
    except requests.exceptions.HTTPError as err:
        raise RuntimeError(f"API returned an HTTP error: {err}") from err
    except requests.exceptions.RequestException as err:
        raise RuntimeError(f"API request failed: {err}") from err
    except ValueError as err:
        raise RuntimeError("API response was not valid JSON.") from err

    docs = payload.get("docs")
    if not isinstance(docs, list):
        raise RuntimeError("Unexpected API response format: missing 'docs' list.")

    # Ensure we only process up to the requested number of records.
    return docs[:limit]


def extract_book_fields(raw_books: list[dict]) -> list[tuple[str, str, int | None]]:
    """Extract and clean (title, author, publication_year) from API records."""
    cleaned_books: list[tuple[str, str, int | None]] = []

    for book in raw_books:
        if not isinstance(book, dict):
            continue

        # Safely extract the title; default to "Unknown Title" if missing or blank.
        raw_title = book.get("title")
        title = raw_title.strip() if isinstance(raw_title, str) and raw_title.strip() else "Unknown Title"

        # author_name is typically a list of strings; join multiple authors with commas.
        raw_authors = book.get("author_name")
        if isinstance(raw_authors, list):
            author_names = [
                name.strip() for name in raw_authors if isinstance(name, str) and name.strip()
            ]
            author = ", ".join(author_names) if author_names else "Unknown Author"
        elif isinstance(raw_authors, str) and raw_authors.strip():
            author = raw_authors.strip()
        else:
            author = "Unknown Author"

        # first_publish_year may be missing; keep it as None (SQL NULL) in that case.
        # Exclude bool because in Python isinstance(True, int) is True.
        raw_year = book.get("first_publish_year")
        if isinstance(raw_year, int) and not isinstance(raw_year, bool):
            publication_year = raw_year
        else:
            publication_year = None

        cleaned_books.append((title, author, publication_year))

    return cleaned_books


def init_database(conn: sqlite3.Connection) -> None:
    """Create the books table and a unique index to prevent duplicate entries."""
    with conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                author TEXT,
                publication_year INTEGER
            )
            """
        )
        # SQLite treats NULL values as distinct in standard UNIQUE constraints.
        # Using COALESCE in a unique index ensures books with NULL publication_year
        # are also deduplicated when the script runs multiple times.
        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_books_unique
            ON books (title, author, COALESCE(publication_year, -1))
            """
        )


def insert_books(
    conn: sqlite3.Connection, books: list[tuple[str, str, int | None]]
) -> tuple[int, int]:
    """Insert books using parameterized queries, skipping duplicates."""
    inserted = 0
    skipped = 0

    with conn:
        for title, author, publication_year in books:
            # Parameterized query (?) prevents SQL injection and handles escaping safely.
            cursor = conn.execute(
                """
                INSERT OR IGNORE INTO books (title, author, publication_year)
                VALUES (?, ?, ?)
                """,
                (title, author, publication_year),
            )
            if cursor.rowcount == 1:
                inserted += 1
            else:
                skipped += 1

    return inserted, skipped


def _build_like_pattern(search_query: str) -> str:
    """Build a case-insensitive SQL LIKE pattern with wildcard characters escaped."""
    escaped = (
        search_query.lower()
        .replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )
    return f"%{escaped}%"


def fetch_stored_books(
    conn: sqlite3.Connection, search_query: str | None = None
) -> list[tuple[int, str, str, int | None]]:
    """Retrieve stored books from SQLite, optionally filtered by keyword."""
    if search_query is None:
        cursor = conn.execute(
            """
            SELECT id, title, author, publication_year
            FROM books
            ORDER BY id ASC
            """
        )
        return cursor.fetchall()

    pattern = _build_like_pattern(search_query)
    # Parameterized LIKE query searches both title and author safely.
    cursor = conn.execute(
        """
        SELECT id, title, author, publication_year
        FROM books
        WHERE LOWER(title) LIKE ? ESCAPE '\\'
           OR LOWER(author) LIKE ? ESCAPE '\\'
        ORDER BY id ASC
        """,
        (pattern, pattern),
    )
    return cursor.fetchall()


def fetch_database_summary(
    conn: sqlite3.Connection, search_query: str
) -> tuple[int, int | None, int | None]:
    """Return (total_matching, oldest_year, newest_year) for the keyword from SQLite."""
    pattern = _build_like_pattern(search_query)
    # SQLite's MIN() and MAX() automatically ignore NULL publication years.
    row = conn.execute(
        """
        SELECT COUNT(*), MIN(publication_year), MAX(publication_year)
        FROM books
        WHERE LOWER(title) LIKE ? ESCAPE '\\'
           OR LOWER(author) LIKE ? ESCAPE '\\'
        """,
        (pattern, pattern),
    ).fetchone()
    return row[0], row[1], row[2]


def _truncate(text: str, max_length: int) -> str:
    """Shorten long text for clean terminal table display."""
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def display_books(
    records: list[tuple[int, str, str, int | None]],
    heading: str = "Stored Books (from books.db):",
) -> None:
    """Print stored book records in a clean, readable table format."""
    if not records:
        print(f"\n{heading}")
        print("No matching book records found in the database.")
        return

    # Cap wide columns so output stays readable in a standard terminal window.
    max_title_width = 40
    max_author_width = 35

    rows = []
    for book_id, title, author, pub_year in records:
        display_title = _truncate(title or "Unknown Title", max_title_width)
        display_author = _truncate(author or "Unknown Author", max_author_width)
        display_year = str(pub_year) if pub_year is not None else "N/A"
        rows.append((str(book_id), display_title, display_author, display_year))

    id_w = max(len("ID"), *(len(r[0]) for r in rows))
    title_w = max(len("Title"), *(len(r[1]) for r in rows))
    author_w = max(len("Author(s)"), *(len(r[2]) for r in rows))
    year_w = max(len("Year"), *(len(r[3]) for r in rows))

    separator = f"+-{'-' * id_w}-+-{'-' * title_w}-+-{'-' * author_w}-+-{'-' * year_w}-+"
    header = (
        f"| {'ID':<{id_w}} | {'Title':<{title_w}} | "
        f"{'Author(s)':<{author_w}} | {'Year':<{year_w}} |"
    )

    print(f"\n{heading}")
    print(separator)
    print(header)
    print(separator)
    for row_id, row_title, row_author, row_year in rows:
        print(
            f"| {row_id:<{id_w}} | {row_title:<{title_w}} | "
            f"{row_author:<{author_w}} | {row_year:<{year_w}} |"
        )
    print(separator)


def display_summary(
    search_query: str,
    total_matching: int,
    oldest_year: int | None,
    newest_year: int | None,
) -> None:
    """Print a short summary of matching records stored in the database."""
    oldest_text = str(oldest_year) if oldest_year is not None else "N/A"
    newest_text = str(newest_year) if newest_year is not None else "N/A"

    print(f"\nSummary for '{search_query}':")
    print(f"- Total matching records in database: {total_matching}")
    print(f"- Oldest publication year: {oldest_text}")
    print(f"- Newest publication year: {newest_text}")


def main() -> int:
    """Coordinate user input, API fetching, SQLite storage, and terminal display."""
    print("=== Open Library Book Explorer ===")
    try:
        query, limit = get_user_search_options()
    except (EOFError, KeyboardInterrupt):
        print("\nSearch cancelled.")
        return 0

    print(f"\nFetching up to {limit} book(s) for '{query}' from {API_BASE_URL} ...")
    try:
        raw_books = fetch_books(query, limit)
    except RuntimeError as err:
        print(f"Error fetching data from API: {err}")
        return 1

    books = extract_book_fields(raw_books)
    if not books:
        print(f"No book records were returned by the API for '{query}'.")
        return 0

    print(f"Extracted {len(books)} book record(s) from the API.")

    conn = None
    try:
        # Open the local SQLite database (created automatically if it does not exist).
        conn = sqlite3.connect(DB_PATH)
        init_database(conn)
        inserted, skipped = insert_books(conn, books)
        print(
            f"Database updated ({DB_PATH.name}): "
            f"{inserted} inserted, {skipped} skipped (duplicate)."
        )

        matching_records = fetch_stored_books(conn, query)
        total_matching, oldest_year, newest_year = fetch_database_summary(conn, query)
    except sqlite3.Error as err:
        print(f"Database error: {err}")
        return 1
    finally:
        # Always close the database connection, even if an error occurs.
        if conn is not None:
            conn.close()

    display_books(
        matching_records,
        heading=f"Matching Books for '{query}' (from {DB_PATH.name}):",
    )
    display_summary(query, total_matching, oldest_year, newest_year)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
