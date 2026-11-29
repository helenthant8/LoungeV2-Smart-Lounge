
import sqlite3
from pathlib import Path

# 1. Database location
DATABASE = Path(__file__).resolve().parent / "lounge_v2.db"


# 2. Connect to the database
def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    # Enable foreign key relationships
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# 3. Create the database tables
def initialize_database():

    with get_connection() as connection:

        # Staff accounts
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
                    CHECK(role IN ('reception', 'fb', 'admin')),
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Verified guest sessions
        connection.execute("""
            CREATE TABLE IF NOT EXISTS guest_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                booking_ref TEXT NOT NULL,
                session_status TEXT DEFAULT 'Active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Lounge tables
        connection.execute("""
            CREATE TABLE IF NOT EXISTS lounge_tables (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_number TEXT UNIQUE NOT NULL,
                capacity INTEGER NOT NULL,
                status TEXT DEFAULT 'Available'
                    CHECK(status IN (
                        'Available',
                        'Reserved',
                        'Occupied',
                        'Cleaning'
                    ))
            )
        """)

        # Table reservation requests
        connection.execute("""
            CREATE TABLE IF NOT EXISTS table_reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guest_session_id INTEGER NOT NULL,
                party_size INTEGER NOT NULL,
                reservation_status TEXT DEFAULT 'Requested',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (guest_session_id)
                    REFERENCES guest_sessions(id)
            )
        """)

        # Table assignments
        connection.execute("""
            CREATE TABLE IF NOT EXISTS table_assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reservation_id INTEGER NOT NULL,
                table_id INTEGER NOT NULL,
                assigned_by INTEGER,
                FOREIGN KEY (reservation_id)
                    REFERENCES table_reservations(id),
                FOREIGN KEY (table_id)
                    REFERENCES lounge_tables(id),
                FOREIGN KEY (assigned_by)
                    REFERENCES users(id)
            )
        """)

        # Customer service requests
        connection.execute("""
            CREATE TABLE IF NOT EXISTS service_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guest_session_id INTEGER NOT NULL,
                table_id INTEGER,
                request_type TEXT NOT NULL,
                request_status TEXT DEFAULT 'New',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (guest_session_id)
                    REFERENCES guest_sessions(id),
                FOREIGN KEY (table_id)
                    REFERENCES lounge_tables(id)
            )
        """)

        # F&B menu
        connection.execute("""
            CREATE TABLE IF NOT EXISTS fb_menu_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                is_available INTEGER DEFAULT 1
            )
        """)

        # Table cleaning tasks
        connection.execute("""
            CREATE TABLE IF NOT EXISTS cleaning_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_id INTEGER NOT NULL,
                task_status TEXT DEFAULT 'Pending',
                employee_id INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (table_id)
                    REFERENCES lounge_tables(id),
                FOREIGN KEY (employee_id)
                    REFERENCES users(id)
            )
        """)

        # Lounge and table QR codes
        connection.execute("""
            CREATE TABLE IF NOT EXISTS qr_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                qr_type TEXT NOT NULL
                    CHECK(qr_type IN ('lounge', 'table')),
                table_id INTEGER,
                token TEXT UNIQUE NOT NULL,
                is_active INTEGER DEFAULT 1,
                FOREIGN KEY (table_id)
                    REFERENCES lounge_tables(id)
            )
        """)

    print("LoungeV2 database initialized successfully!")



# 4. Add fictional demonstration tables
def seed_demo_tables():

    demo_tables = [
        (f"T{i:02d}", 4)
        for i in range(1, 31)
    ]

    with get_connection() as connection:

        connection.executemany("""
            INSERT OR IGNORE INTO lounge_tables (
                table_number,
                capacity
            )
            VALUES (?, ?)
        """, demo_tables)

    print("30 demonstration tables are ready!")


# 5. Run database initialization
if __name__ == "__main__":
    initialize_database()
    seed_demo_tables()
