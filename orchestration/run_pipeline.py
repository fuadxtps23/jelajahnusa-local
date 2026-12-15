
import subprocess
import sys
import json
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "storage" / "reports"
LOGS = ROOT / "orchestration" / "logs"

LOGS.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

timestamp = datetime.now().astimezone()
run_id = timestamp.strftime("%Y%m%d_%H%M%S")

log_file = LOGS / f"pipeline_{run_id}.json"
answers_file = REPORTS / "answers.txt"

steps = []


def log_step(name, status, message):
    result = {
        "step": name,
        "status": status,
        "message": message,
        "timestamp": datetime.now().astimezone().isoformat()
    }

    steps.append(result)

    print(f"[{status}] {name}: {message}")


def save_log():
    log_file.write_text(
        json.dumps(steps, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


def run_pipeline():
    print("=" * 50)
    print("JELAJAHNUSA - LOCAL DATA PIPELINE")
    print(f"Run ID: {run_id}")
    print("=" * 50)

    # STEP 1: DATA VALIDATION
    required_files = [
        ROOT / "data" / "bookings-2026.csv",
        ROOT / "data" / "reviews-2026.jsonl"
    ]

    missing = [
        str(path.name)
        for path in required_files
        if not path.exists()
    ]

    if missing:
        log_step(
            "Data Validation",
            "FAILED",
            f"File tidak ditemukan: {missing}"
        )
        save_log()
        return False

    log_step(
        "Data Validation",
        "SUCCESS",
        "Semua file input tersedia."
    )

    # STEP 2: RUN ANALYTICS
    command = [
        "docker",
        "compose",
        "--profile",
        "tools",
        "run",
        "--rm",
        "analytics"
    ]

    try:
        result = subprocess.run(
            command,
            cwd=ROOT,
            text=True
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"Analytics exit code: {result.returncode}"
            )

        log_step(
            "Analytics Pipeline",
            "SUCCESS",
            "Cleaning, transform, query, dan sentiment selesai."
        )

    except Exception as error:
        log_step(
            "Analytics Pipeline",
            "FAILED",
            str(error)
        )
        save_log()
        return False

    # STEP 3: VERIFY OUTPUT
    expected_outputs = [
        REPORTS / "bookings_clean.parquet",
        REPORTS / "q1_revenue_per_month.csv",
        REPORTS / "q2_top_destinations.csv",
        REPORTS / "q3_cancel_rate.csv",
        REPORTS / "review_insights.json"
    ]

    missing_outputs = [
        path.name
        for path in expected_outputs
        if not path.exists() or path.stat().st_size == 0
    ]

    insight_files = list(
        (REPORTS / "insights").glob("*.md")
    ) if (REPORTS / "insights").exists() else []

    if missing_outputs or not insight_files:
        log_step(
            "Output Validation",
            "FAILED",
            f"Output hilang: {missing_outputs}; "
            f"Markdown ditemukan: {len(insight_files)}"
        )
        save_log()
        return False

    log_step(
        "Output Validation",
        "SUCCESS",
        f"{len(expected_outputs)} output utama dan "
        f"{len(insight_files)} laporan destinasi tersedia."
    )

    # STEP 4: GENERATE PIPELINE REPORT
    answers = f"""JELAJAHNUSA PIPELINE REPORT

Run ID: {run_id}
Execution time: {timestamp.isoformat()}
Overall status: SUCCESS

Pipeline stages:
1. Data Validation: SUCCESS
2. Analytics Pipeline: SUCCESS
3. Output Validation: SUCCESS

Generated reports:
- bookings_clean.parquet
- q1_revenue_per_month.csv
- q2_top_destinations.csv
- q3_cancel_rate.csv
- review_insights.json
- {len(insight_files)} destination Markdown reports

AI fallback:
Review sentiment and destination summaries use
rule-based processing. Amazon Comprehend and
Amazon Bedrock are not connected in this local demo.

Orchestration:
Python local orchestrator simulating AWS Step Functions.
"""

    answers_file.write_text(
        answers,
        encoding="utf-8"
    )

    log_step(
        "Report Generation",
        "SUCCESS",
        "answers.txt berhasil dibuat."
    )

    # STEP 5: NOTIFICATION
    log_step(
        "Notification",
        "SUCCESS",
        "JelajahNusa pipeline berhasil dijalankan."
    )

    save_log()

    print("=" * 50)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print(f"Report: {answers_file}")
    print(f"Log: {log_file}")
    print("=" * 50)

    return True


if __name__ == "__main__":
    success = run_pipeline()
    sys.exit(0 if success else 1)

