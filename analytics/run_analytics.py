
import os
import json
import re
import time
from pathlib import Path

import pandas as pd
import duckdb
import pymysql

DATA = Path(os.getenv("DATA_DIR", "/data"))
OUT = Path("/storage/reports")
INSIGHTS_DIR = OUT / "insights"

OUT.mkdir(parents=True, exist_ok=True)
INSIGHTS_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# B4 - DATA CLEANING DAN ANALYTICS
# ==========================================

bookings = pd.read_csv(DATA / "bookings-2026.csv")

bookings["booking_date"] = pd.to_datetime(
    bookings["booking_date"], errors="coerce"
)
bookings["total_price"] = pd.to_numeric(
    bookings["total_price"], errors="coerce"
)

bookings = bookings.dropna(
    subset=["booking_id", "booking_date", "total_price"]
)
bookings = bookings[
    bookings["booking_id"].astype(str).str.strip() != ""
]
bookings = bookings.drop_duplicates(subset=["booking_id"])

bookings["year"] = bookings["booking_date"].dt.year
bookings["month"] = bookings["booking_date"].dt.month

bookings.to_parquet(OUT / "bookings_clean.parquet", index=False)

con = duckdb.connect()
con.register("bookings_clean", bookings)

monthly = con.execute("""
    SELECT year, month,
           SUM(total_price) AS revenue,
           COUNT(*) AS booking_count
    FROM bookings_clean
    WHERE year = 2026
    GROUP BY year, month
    ORDER BY month
""").df()

top = con.execute("""
    WITH totals AS (
        SELECT SUM(total_price) total_revenue
        FROM bookings_clean
    )
    SELECT destination,
           SUM(total_price) revenue,
           ROUND(
               100.0 * SUM(total_price) /
               (SELECT total_revenue FROM totals), 2
           ) revenue_share_pct
    FROM bookings_clean
    GROUP BY destination
    ORDER BY revenue DESC
    LIMIT 10
""").df()

cancel = con.execute("""
    SELECT payment_method,
           ROUND(
               100.0 * SUM(
                   CASE WHEN status='CANCELLED' THEN 1 ELSE 0 END
               ) / COUNT(*), 2
           ) cancel_rate_pct
    FROM bookings_clean
    GROUP BY payment_method
    ORDER BY payment_method
""").df()

monthly.to_csv(OUT / "q1_revenue_per_month.csv", index=False)
top.to_csv(OUT / "q2_top_destinations.csv", index=False)
cancel.to_csv(OUT / "q3_cancel_rate.csv", index=False)

con.close()

# ==========================================
# B5 - REVIEW SENTIMENT ANALYSIS
# ==========================================

positive = {
    "bagus", "ramah", "puas", "wonderful",
    "friendly", "indah", "nyaman", "enak"
}

negative = {
    "kurang", "lambat", "terlambat", "buruk",
    "kotor", "jelek", "bad", "slow", "dirty"
}

stopwords = {
    "yang", "dengan", "tetapi", "sangat", "untuk",
    "kurang", "this", "that", "was", "were",
    "dan", "atau", "saya", "the", "and", "but",
    "hotel", "proses", "check", "in", "trip"
}

reviews_file = DATA / "reviews-2026.jsonl"

reviews = [
    json.loads(line)
    for line in reviews_file.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

analyzed_reviews = []

for review in reviews:
    review_text = review["review_text"]
    words = re.findall(
        r"[a-zA-ZÀ-ÿ]+",
        review_text.lower()
    )

    # Deteksi frasa negatif seperti "kurang nyaman".
    negated_positive = any(
        words[i] == "kurang"
        and i + 1 < len(words)
        and words[i + 1] in positive
        for i in range(len(words))
    )

    pos = len(set(words) & positive)
    neg = len(set(words) & negative)

    if negated_positive:
        pos -= 1
        neg += 1

    if pos > 0 and neg > 0:
        sentiment = "MIXED"
    elif pos > 0:
        sentiment = "POSITIVE"
    elif neg > 0:
        sentiment = "NEGATIVE"
    else:
        sentiment = "NEUTRAL"

    analyzed_reviews.append({
        "review_id": review["review_id"],
        "destination": review["destination"],
        "review_text": review_text,
        "language": review.get("language", "unknown"),
        "sentiment": sentiment
    })

# ==========================================
# SIMPAN HASIL KE MYSQL
# ==========================================

connection = None

for attempt in range(10):
    try:
        connection = pymysql.connect(
            host=os.getenv("DB_HOST", "db"),
            user=os.getenv("DB_USER", "jn_app"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME", "jelajahnusa"),
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor
        )
        break
    except pymysql.MySQLError:
        if attempt == 9:
            raise
        print("Menunggu koneksi MySQL...")
        time.sleep(3)

try:
    with connection.cursor() as cursor:
        sql = """
            INSERT INTO review_analysis
            (destination, review_id, review_text, language, sentiment)
            VALUES (%s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                review_text = VALUES(review_text),
                language = VALUES(language),
                sentiment = VALUES(sentiment)
        """

        values = [
            (
                r["destination"],
                r["review_id"],
                r["review_text"],
                r["language"],
                r["sentiment"]
            )
            for r in analyzed_reviews
        ]

        cursor.executemany(sql, values)

    connection.commit()

finally:
    connection.close()

print(f"{len(analyzed_reviews)} review berhasil disimpan ke MySQL.")

# ==========================================
# RINGKASAN PER DESTINASI
# ==========================================

summaries = {}

destinations = sorted({
    r["destination"] for r in analyzed_reviews
})

for destination in destinations:
    selected = [
        r for r in analyzed_reviews
        if r["destination"] == destination
    ]

    negative_reviews = [
        r for r in selected
        if r["sentiment"] in ("NEGATIVE", "MIXED")
    ]

    complaint_tokens = []

    for review in negative_reviews:
        words = re.findall(
            r"[a-zA-ZÀ-ÿ]{4,}",
            review["review_text"].lower()
        )

        complaint_tokens.extend(
            word for word in words
            if word not in stopwords
            and word not in positive
            and word not in negative
        )

    counts = {}

    for token in complaint_tokens:
        counts[token] = counts.get(token, 0) + 1

    keywords = sorted(
        counts.items(),
        key=lambda item: (-item[1], item[0])
    )[:5]

    keyword_list = [word for word, count in keywords]

    sentiment_counts = {
        sentiment: sum(
            1 for r in selected
            if r["sentiment"] == sentiment
        )
        for sentiment in (
            "POSITIVE", "NEGATIVE", "NEUTRAL", "MIXED"
        )
    }

    summaries[destination] = {
        "review_count": len(selected),
        "sentiment_counts": sentiment_counts,
        "negative_or_mixed_count": len(negative_reviews),
        "top_complaint_keywords": keyword_list,
        "note": "Rule-based fallback; not Amazon Comprehend or Bedrock."
    }

    # Buat laporan Markdown per destinasi.
    keyword_text = (
        ", ".join(keyword_list)
        if keyword_list else "Tidak ditemukan keluhan utama."
    )

    if negative_reviews:
        complaint_section = f"""
    Ditemukan {len(negative_reviews)} review negatif atau campuran.

    Kata kunci yang ditemukan: {keyword_text}

    Tim pengelola disarankan mengevaluasi masalah tersebut
    untuk meningkatkan kualitas layanan.
    """
    else:
        complaint_section = """
    Tidak ditemukan review negatif atau campuran.

    Berdasarkan data yang tersedia, belum ada keluhan utama
    yang perlu ditindaklanjuti.
    """

    report = f"""# Review Insights: {destination}

## Ringkasan

- Total review: {len(selected)}
- Review positif: {sentiment_counts['POSITIVE']}
- Review negatif: {sentiment_counts['NEGATIVE']}
- Review netral: {sentiment_counts['NEUTRAL']}
- Review campuran: {sentiment_counts['MIXED']}

## Keluhan Utama

{complaint_section}

## Metode Analisis

Ringkasan ini dibuat menggunakan rule-based fallback
berbasis kata kunci. Amazon Bedrock dan Amazon Comprehend
tidak digunakan dalam simulasi lokal ini.

Bahasa review menggunakan informasi dari dataset,
bukan hasil deteksi otomatis Comprehend.
"""

    safe_name = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        destination
    )

    (INSIGHTS_DIR / f"{safe_name}.md").write_text(
        report,
        encoding="utf-8"
    )

# Simpan JSON agregat.
(OUT / "review_insights.json").write_text(
    json.dumps(summaries, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("Analytics selesai.")
print("Laporan tersimpan di /storage/reports/")
print("Insight Markdown tersimpan di /storage/reports/insights/")
