"""
Assignment 1 - Question 2
Fetch student/user names from the JSONPlaceholder API, generate simulated test
scores locally (0-100), calculate summary statistics (average, highest, lowest),
print a clean terminal report, and save a Matplotlib bar chart as student_scores.png.
"""

from pathlib import Path
import random

import matplotlib
import requests

# Use a non-interactive backend so saving the chart works cleanly without opening a GUI window.
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# Constants for the API endpoint, request timeout, score range, and chart output path.
API_URL = "https://jsonplaceholder.typicode.com/users"
REQUEST_TIMEOUT_SECONDS = 15
MIN_SCORE = 0
MAX_SCORE = 100
CHART_PATH = Path(__file__).resolve().parent / "student_scores.png"


def fetch_student_names(api_url: str) -> list[str]:
    """Fetch student/user names from the JSONPlaceholder API."""
    try:
        response = requests.get(api_url, timeout=REQUEST_TIMEOUT_SECONDS)
        # Raise an HTTPError for bad status codes (4xx / 5xx).
        response.raise_for_status()
        users = response.json()
    except requests.exceptions.Timeout as err:
        raise RuntimeError(
            f"API request timed out after {REQUEST_TIMEOUT_SECONDS} seconds."
        ) from err
    except requests.exceptions.ConnectionError as err:
        raise RuntimeError(
            "Network error: could not connect to the JSONPlaceholder API."
        ) from err
    except requests.exceptions.HTTPError as err:
        raise RuntimeError(f"API returned an HTTP error: {err}") from err
    except requests.exceptions.RequestException as err:
        raise RuntimeError(f"API request failed: {err}") from err
    except ValueError as err:
        raise RuntimeError("API response was not valid JSON.") from err

    if not isinstance(users, list):
        raise RuntimeError("Unexpected API response format: expected a list of users.")

    names: list[str] = []
    for user in users:
        if not isinstance(user, dict):
            continue
        raw_name = user.get("name")
        if isinstance(raw_name, str) and raw_name.strip():
            names.append(raw_name.strip())

    return names


def generate_simulated_scores(student_names: list[str]) -> list[tuple[str, int]]:
    """Generate random simulated test scores (0 to 100) locally for each student."""
    # Note: These scores are simulated locally for demonstration; they do not come from the API.
    # You can add random.seed(42) before the loop if you want repeatable scores across runs.
    return [
        (name, random.randint(MIN_SCORE, MAX_SCORE))
        for name in student_names
    ]


def analyze_scores(student_scores: list[tuple[str, int]]) -> dict:
    """Calculate average, highest, and lowest simulated scores."""
    if not student_scores:
        raise ValueError("Cannot analyze scores: student score list is empty.")

    scores = [score for _, score in student_scores]
    average_score = sum(scores) / len(scores)
    highest_score = max(scores)
    lowest_score = min(scores)

    # Collect all matching names in case of a tie for highest or lowest score.
    highest_students = [
        name for name, score in student_scores if score == highest_score
    ]
    lowest_students = [
        name for name, score in student_scores if score == lowest_score
    ]

    return {
        "average": average_score,
        "highest_score": highest_score,
        "highest_students": highest_students,
        "lowest_score": lowest_score,
        "lowest_students": lowest_students,
    }


def display_report(student_scores: list[tuple[str, int]], summary: dict) -> None:
    """Display simulated student scores and analysis summary in the terminal."""
    name_w = max(len("Student Name"), *(len(name) for name, _ in student_scores))
    score_w = max(len("Simulated Score"), *(len(str(score)) for _, score in student_scores))

    separator = f"+-{'-' * name_w}-+-{'-' * score_w}-+"
    header = f"| {'Student Name':<{name_w}} | {'Simulated Score':<{score_w}} |"

    print("\nStudent Test Scores (Simulated Locally: 0-100)")
    print(separator)
    print(header)
    print(separator)
    for name, score in student_scores:
        print(f"| {name:<{name_w}} | {score:>{score_w}} |")
    print(separator)

    highest_names = ", ".join(summary["highest_students"])
    lowest_names = ", ".join(summary["lowest_students"])

    print("\nSummary (Simulated Scores):")
    print(f"- Total students: {len(student_scores)}")
    print(f"- Average score: {summary['average']:.2f}")
    print(f"- Highest score: {summary['highest_score']} ({highest_names})")
    print(f"- Lowest score: {summary['lowest_score']} ({lowest_names})")


def create_score_chart(
    student_scores: list[tuple[str, int]],
    summary: dict,
    output_path: Path,
) -> None:
    """Create and save a labeled bar chart of simulated student scores."""
    names = [name for name, _ in student_scores]
    scores = [score for _, score in student_scores]

    # Highlight highest (green) and lowest (red) bars for quick visual scanning.
    bar_colors = []
    for score in scores:
        if score == summary["highest_score"]:
            bar_colors.append("#2e8b57")
        elif score == summary["lowest_score"]:
            bar_colors.append("#d9534f")
        else:
            bar_colors.append("steelblue")

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(names, scores, color=bar_colors, edgecolor="black", linewidth=0.5)

    # Add a dashed horizontal line showing the average score.
    ax.axhline(
        summary["average"],
        color="#333333",
        linestyle="--",
        linewidth=1.5,
        label=f"Average ({summary['average']:.2f})",
    )

    # Label each bar with its exact score.
    for bar, score in zip(bars, scores):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            str(score),
            ha="center",
            va="bottom",
            fontsize=9,
        )

    ax.set_title("Student Test Scores (Simulated Scores)")
    ax.set_xlabel("Student")
    ax.set_ylabel("Simulated Score (0–100)")
    ax.set_ylim(0, 110)
    plt.xticks(rotation=30, ha="right")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.legend()

    plt.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def main() -> int:
    """Run the full student score fetching, simulation, analysis, and charting workflow."""
    print(f"Fetching student names from: {API_URL}")
    try:
        student_names = fetch_student_names(API_URL)
    except RuntimeError as err:
        print(f"Error fetching student names: {err}")
        return 1

    if not student_names:
        print("No student names were returned by the API.")
        return 0

    print(f"Fetched {len(student_names)} student name(s).")
    print("Note: Test scores below are simulated locally (0-100).")

    student_scores = generate_simulated_scores(student_names)
    summary = analyze_scores(student_scores)
    display_report(student_scores, summary)

    try:
        create_score_chart(student_scores, summary, CHART_PATH)
    except OSError as err:
        print(f"Error saving chart to {CHART_PATH.name}: {err}")
        return 1

    print(f"\nBar chart saved to: {CHART_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
