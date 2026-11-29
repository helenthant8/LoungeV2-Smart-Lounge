
import os
import sqlite3
import secrets
from pathlib import Path
from urllib.parse import urlencode

import qrcode

from database import get_connection


# 1. Project configuration
BASE_DIR = Path(__file__).resolve().parent
QR_FOLDER = BASE_DIR / "qr_codes"

# Local testing address.
# Later, replace this with your deployed application URL.
APP_BASE_URL = os.getenv(
    "APP_BASE_URL",
    "http://localhost:8501"
)


# 2. Generate a QR image
def generate_qr(url, filename):

    QR_FOLDER.mkdir(exist_ok=True)

    image = qrcode.make(url)

    file_path = QR_FOLDER / filename
    image.save(file_path)

    return file_path


# 3. Create or reuse a lounge QR token
def get_lounge_token():

    with get_connection() as connection:

        existing = connection.execute("""
            SELECT token
            FROM qr_codes
            WHERE qr_type = 'lounge'
            AND table_id IS NULL
            AND is_active = 1
            LIMIT 1
        """).fetchone()

        if existing:
            return existing["token"]

        token = secrets.token_urlsafe(32)

        connection.execute("""
            INSERT INTO qr_codes (
                qr_type,
                table_id,
                token
            )
            VALUES ('lounge', NULL, ?)
        """, (token,))

        return token


# 4. Create or reuse a table QR token
def get_table_token(table_id):

    with get_connection() as connection:

        existing = connection.execute("""
            SELECT token
            FROM qr_codes
            WHERE qr_type = 'table'
            AND table_id = ?
            AND is_active = 1
            LIMIT 1
        """, (table_id,)).fetchone()

        if existing:
            return existing["token"]

        token = secrets.token_urlsafe(32)

        connection.execute("""
            INSERT INTO qr_codes (
                qr_type,
                table_id,
                token
            )
            VALUES ('table', ?, ?)
        """, (table_id, token))

        return token


# 5. Build the QR destination URL
def build_qr_url(token):

    query = urlencode({
        "page": "customer",
        "token": token
    })

    return f"{APP_BASE_URL}/?{query}"


# 6. Generate lounge and table QR codes
def generate_all_qr_codes():

    lounge_token = get_lounge_token()

    lounge_url = build_qr_url(lounge_token)

    lounge_path = generate_qr(
        lounge_url,
        "lounge_qr.png"
    )

    print("Lounge QR created:", lounge_path)

    with get_connection() as connection:

        tables = connection.execute("""
            SELECT id, table_number
            FROM lounge_tables
            ORDER BY table_number
        """).fetchall()

    for table in tables:

        token = get_table_token(table["id"])

        table_url = build_qr_url(token)

        filename = f"{table['table_number']}_qr.png"

        file_path = generate_qr(
            table_url,
            filename
        )

        print("Table QR created:", file_path)

    print("\nAll QR codes generated successfully!")


# 7. Run the QR service
if __name__ == "__main__":
    generate_all_qr_codes()
