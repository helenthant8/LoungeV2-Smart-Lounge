import streamlit as st
import sqlite3
import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv
from database import get_connection, initialize_database, seed_demo_tables


# ============================================================
# MARHABA SMART LOUNGE — RECEPTION ACCESS VERIFICATION
# Independent learning prototype. Not connected to Visa,
# Mastercard, or any live lounge eligibility provider.
# ============================================================

st.set_page_config(
    page_title="Marhaba | Reception",
    page_icon="🛎️",
    layout="wide"
)

load_dotenv()

PINK = "#73052F"

# DEMO CONFIGURATION — fictional benefit rules
CARD_BENEFIT_RULES = {
    "DEMO_STANDARD": {
        "label": "Demo Standard",
        "max_guests": 0
    },
    "DEMO_PREMIUM_1": {
        "label": "Demo Premium — 1 Guest",
        "max_guests": 1
    },
    "DEMO_PREMIUM_2": {
        "label": "Demo Premium — 2 Guests",
        "max_guests": 2
    }
}

# ------------------------------------------------------------
# 1. ADDITIVE DATABASE TABLE
# Leaves all existing LoungeV2 tables unchanged.
# ------------------------------------------------------------

def initialize_reception_table():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS access_verifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                booking_ref TEXT NOT NULL,
                card_program TEXT NOT NULL
                    CHECK(card_program IN ('Visa', 'Mastercard')),
                verification_method TEXT NOT NULL
                    CHECK(verification_method IN ('QR checked externally',
                                                  'Manual card check')),
                verification_reference TEXT,
                cardholder_name TEXT,
                guest_count INTEGER NOT NULL DEFAULT 0,
                verification_status TEXT NOT NULL DEFAULT 'Verified',
                verified_by TEXT NOT NULL,
                benefit_profile TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Read the current schema, then add missing columns without
        # deleting or resetting existing verification records.
        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(access_verifications)"
            ).fetchall()
        }

        migrations = {
            "benefit_profile": "ALTER TABLE access_verifications ADD COLUMN benefit_profile TEXT NOT NULL DEFAULT 'DEMO_STANDARD'",
            "rejection_reason": "ALTER TABLE access_verifications ADD COLUMN rejection_reason TEXT",
            "email": "ALTER TABLE access_verifications ADD COLUMN email TEXT",
            "mobile": "ALTER TABLE access_verifications ADD COLUMN mobile TEXT",
            "notification_channel": "ALTER TABLE access_verifications ADD COLUMN notification_channel TEXT",
            "notification_status": "ALTER TABLE access_verifications ADD COLUMN notification_status TEXT",
        }

        for column_name, sql in migrations.items():
            if column_name not in columns:
                connection.execute(sql)


def get_dashboard_metrics():
    with get_connection() as connection:
        guests = connection.execute("""
            SELECT COUNT(*) AS total
            FROM guest_sessions
            WHERE session_status = 'Active'
        """).fetchone()["total"]

        verified_today = connection.execute("""
            SELECT COUNT(*) AS total
            FROM access_verifications
            WHERE date(created_at) = date('now', 'localtime')
              AND verification_status = 'Verified'
        """).fetchone()["total"]

        pending_tables = connection.execute("""
            SELECT COUNT(*) AS total
            FROM table_reservations
            WHERE reservation_status = 'Requested'
        """).fetchone()["total"]

    return guests, verified_today, pending_tables

def get_verification_analytics():
    with get_connection() as connection:

        total = connection.execute("""
            SELECT COUNT(*) AS total
            FROM access_verifications
        """).fetchone()["total"]

        verified = connection.execute("""
            SELECT COUNT(*) AS total
            FROM access_verifications
            WHERE verification_status = 'Verified'
        """).fetchone()["total"]

        rejected = connection.execute("""
            SELECT COUNT(*) AS total
            FROM access_verifications
            WHERE verification_status = 'Rejected'
        """).fetchone()["total"]

        visa = connection.execute("""
            SELECT COUNT(*) AS total
            FROM access_verifications
            WHERE card_program = 'Visa'
        """).fetchone()["total"]

        mastercard = connection.execute("""
            SELECT COUNT(*) AS total
            FROM access_verifications
            WHERE card_program = 'Mastercard'
        """).fetchone()["total"]

        notifications_sent = connection.execute("""
            SELECT COUNT(*) AS total
            FROM access_verifications
            WHERE notification_status = 'Sent'
        """).fetchone()["total"]

        success_rate = (
            (verified / total) * 100
            if total > 0
            else 0
        )

        return {
            "total": total,
            "verified": verified,
            "rejected": rejected,
            "visa": visa,
            "mastercard": mastercard,
            "notifications_sent": notifications_sent,
            "success_rate": success_rate
        }

def get_analytics_data():
    with get_connection() as connection:

        # Verification status breakdown
        status_data = connection.execute("""
            SELECT verification_status, COUNT(*) AS total
            FROM access_verifications
            GROUP BY verification_status
        """).fetchall()

        # Card programme breakdown
        card_data = connection.execute("""
            SELECT card_program, COUNT(*) AS total
            FROM access_verifications
            GROUP BY card_program
        """).fetchall()

        # Daily verification trend
        daily_data = connection.execute("""
            SELECT date(created_at) AS day, COUNT(*) AS total
            FROM access_verifications
            GROUP BY date(created_at)
            ORDER BY day
        """).fetchall()

        # Guest count analytics
        guest_data = connection.execute("""
            SELECT guest_count, COUNT(*) AS total
            FROM access_verifications
            GROUP BY guest_count
            ORDER BY guest_count
        """).fetchall()

        return status_data, card_data, daily_data, guest_data


def get_recent_verifications(limit=20):
    with get_connection() as connection:
        return connection.execute("""
            SELECT
                booking_ref,
                card_program,
                benefit_profile,
                verification_method,
                cardholder_name,
                guest_count,
                verification_status,
                rejection_reason,
                email,
                mobile,
                notification_channel,
                notification_status,
                verified_by,
                created_at
            FROM access_verifications
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)
        ).fetchall()


def get_table_requests():
    with get_connection() as connection:
        return connection.execute("""
            SELECT
                tr.id,
                gs.booking_ref,
                tr.party_size,
                tr.reservation_status,
                tr.created_at
            FROM table_reservations tr
            JOIN guest_sessions gs
                ON gs.id = tr.guest_session_id
            WHERE tr.reservation_status = 'Requested'
            ORDER BY tr.id DESC
        """).fetchall()


def send_email_notification(to_email, subject, body):
    """Send email through Gmail SMTP using SSL."""

    gmail_address = os.getenv("GMAIL_ADDRESS")
    gmail_app_password = os.getenv("GMAIL_APP_PASSWORD")

    if not gmail_address or not gmail_app_password:
        raise RuntimeError(
            "Gmail is not configured. Check GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env."
        )

    message = EmailMessage()
    message["From"] = gmail_address
    message["To"] = to_email
    message["Subject"] = subject
    message.set_content(body)

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(gmail_address, gmail_app_password)
        server.send_message(message)


def send_sms_notification(to_mobile, body):
    """Send SMS through Twilio. Credentials are read from environment variables."""
    from twilio.rest import Client

    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    from_number = os.getenv("TWILIO_PHONE_NUMBER")
    if not account_sid or not auth_token or not from_number:
        raise RuntimeError(
            "Twilio is not configured. Set TWILIO_ACCOUNT_SID, "
            "TWILIO_AUTH_TOKEN and TWILIO_PHONE_NUMBER in .env."
        )

    client = Client(account_sid, auth_token)
    client.messages.create(body=body, from_=from_number, to=to_mobile)

def notify_passenger(email, mobile, channel, status, booking_ref, reason=None):
    """Send notifications independently so one failure does not stop the other."""

    subject = f"Lounge access update - {booking_ref}"

    if status == "Verified":
        body = (
            f"Your lounge access check for booking {booking_ref} was recorded as successful. "
            "Please speak with reception if you need assistance."
        )
    else:
        body = (
            f"Your lounge access check for booking {booking_ref} was not approved. "
            f"Reason: {reason or 'Please speak with reception for details.'} "
            "Please contact reception to discuss the next steps."
        )

    outcomes = []

    if channel in ("Email", "Both"):
        try:
            send_email_notification(email, subject, body)
            outcomes.append("Email sent")
        except Exception as e:
            outcomes.append(f"Email failed: {e}")

    if channel in ("SMS", "Both"):
        try:
            send_sms_notification(mobile, body)
            outcomes.append("SMS sent")
        except Exception as e:
            outcomes.append(f"SMS failed: {e}")

    return " | ".join(outcomes)


def record_verified_guest(
    booking_ref,
    card_program,
    verification_method,
    verification_reference,
    cardholder_name,
    guest_count,
    benefit_profile,
    verified_by,
    email,
    mobile,
    notification_channel,
    notification_consent
):
    """Save a verified or rejected attempt; only verified access creates a session."""
    booking_ref = booking_ref.strip().upper()
    verified_by = verified_by.strip()
    email = email.strip()
    mobile = mobile.strip()

    if not booking_ref:
        raise ValueError("Enter a booking reference.")
    if not verified_by:
        raise ValueError("Enter the staff member's name or staff ID.")
    if not email and not mobile:
        raise ValueError("Enter at least one passenger contact method: email or mobile.")
    if email and ("@" not in email or "." not in email.split("@")[-1]):
        raise ValueError("Enter a valid email address.")
    if mobile:
        mobile_digits = "".join(character for character in mobile if character.isdigit())
        if not 7 <= len(mobile_digits) <= 15:
            raise ValueError("Enter a valid mobile number, including country code.")
    if notification_consent:
        if notification_channel in ("Email", "Both") and not email:
            raise ValueError("An email address is required for the selected notification channel.")
        if notification_channel in ("SMS", "Both") and not mobile:
            raise ValueError("A mobile number is required for the selected notification channel.")
    if benefit_profile not in CARD_BENEFIT_RULES:
        raise ValueError("Select a valid demo benefit profile.")

    guest_count = int(guest_count)
    if guest_count < 0:
        raise ValueError("Guest count cannot be negative.")

    max_guests = CARD_BENEFIT_RULES[benefit_profile]["max_guests"]
    benefit_label = CARD_BENEFIT_RULES[benefit_profile]["label"]

    # Guest allowance failures are saved as Rejected records.
    if guest_count > max_guests:
        status = "Rejected"
        rejection_reason = (
            f"Guest allowance exceeded. Selected benefit: {benefit_label}. "
            f"Maximum accompanying guests: {max_guests}. "
            f"Guests entered: {guest_count}."
        )
    else:
        status = "Verified"
        rejection_reason = None

    with get_connection() as connection:
        if status == "Verified":
            existing = connection.execute("""
                SELECT id
                FROM guest_sessions
                WHERE booking_ref = ?
                  AND session_status = 'Active'
                LIMIT 1
            """, (booking_ref,)).fetchone()

            if existing:
                raise ValueError(
                    "This booking reference already has an active guest session."
                )

        inserted_record = connection.execute("""
            INSERT INTO access_verifications (
                booking_ref,
                card_program,
                verification_method,
                verification_reference,
                cardholder_name,
                guest_count,
                verification_status,
                rejection_reason,
                benefit_profile,
                verified_by,
                email,
                mobile,
                notification_channel,
                notification_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            booking_ref,
            card_program,
            verification_method,
            verification_reference.strip() or None,
            cardholder_name.strip() or None,
            guest_count,
            status,
            rejection_reason,
            benefit_profile,
            verified_by,
            email or None,
            mobile or None,
            notification_channel if notification_consent else "Not requested",
            "Pending" if notification_consent else "Not requested"
        ))

        # Rejected attempts are logged, but never create an active session.
        if status == "Verified":
            connection.execute("""
                INSERT INTO guest_sessions (
                    booking_ref,
                    session_status
                )
                VALUES (?, 'Active')
            """, (booking_ref,))

    notification_result = "Notification not requested."
    if notification_consent:
        try:
            notification_result = notify_passenger(
                email=email,
                mobile=mobile,
                channel=notification_channel,
                status=status,
                booking_ref=booking_ref,
                reason=rejection_reason
            )
            notification_db_status = "Sent"
        except Exception as notification_error:
            notification_result = f"Notification not sent: {notification_error}"
            notification_db_status = "Failed"

        with get_connection() as connection:
            connection.execute(
                "UPDATE access_verifications SET notification_status = ? WHERE id = ?",
                (notification_db_status, inserted_record.lastrowid)
            )

    return status, rejection_reason or "Guest session registered successfully.", notification_result


# ------------------------------------------------------------
# Notification setup: install python-dotenv and twilio; configure .env.
# 2. PAGE STYLING
# ------------------------------------------------------------

st.markdown(
    f"""
    <style>
    
    
    .main .block-container {{
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }}
    .brand-kicker {{
        color: #D4AF37;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 2px;
        margin-bottom: 8px;
    }}
    .hero {{
        background: linear-gradient(115deg, #0B3D2E 0%, #176B4B 100%);
        color: white;
        padding: 28px 32px;
        border-radius: 18px;
        margin: 12px 0 24px 0;
    }}
    .hero h1 {{
        color: white !important;
        font-size: clamp(30px, 4vw, 42px);
        line-height: 1.1;
        margin: 0 0 8px 0;
    }}
    .hero p {{
        color: white !important;
        margin: 0;
        font-size: 15px;
    }}
    div.stButton > button[kind="primary"] {{
        background: #D4AF37;
        border: 1px solid #D4AF37;
        color: white;
        border-radius: 9px;
        font-weight: 700;
    }}
    div.stButton > button[kind="primary"]:hover {{
        background: #B8962E;
        border-color: #B8962E;
        color: white;
    }}
    </style>
    """,
    unsafe_allow_html=True
)


# ------------------------------------------------------------
# 3. INITIALIZE
# ------------------------------------------------------------

try:
    initialize_database()
    seed_demo_tables()
    initialize_reception_table()
except Exception as error:
    st.error(f"Database initialization error: {error}")
    st.stop()


# ------------------------------------------------------------
# 4. HEADER
# ------------------------------------------------------------

header_left, theme_column = st.columns([5, 2])

with header_left:
    st.image("assets/loungev2 gold.png", width=180)
    st.markdown(
    '<div class="brand-kicker">LOUNGEV2 · LOUNGE OPERATIONS</div>',
    unsafe_allow_html=True
)
    st.title("Reception Dashboard")



with theme_column:
    selected_theme = st.selectbox(
        "Theme",
        ["🌙 Dark", "☀️ Light"],
        key="dashboard_theme"
    )
st.markdown(
    """
    <section class="hero">
        <h1>Your lounge. Your warmth.</h1>
        <p>
            Verify passenger access, register guest sessions
            and coordinate lounge operations.
        </p>
    </section>
    """,
    unsafe_allow_html=True
)

st.warning(
    "Prototype limitation: this dashboard does not connect to Visa, "
    "Mastercard, Visa Airport Companion or Mastercard Travel Pass. "
    "Reception staff must independently confirm eligibility in the "
    "authorised provider process before recording a passenger as verified. "
    "The QR option below records an external check; it does not validate "
    "a third-party QR code."
)


# ------------------------------------------------------------
# 5. DASHBOARD METRICS
# ------------------------------------------------------------

try:
    active_guests, verified_today, pending_tables = get_dashboard_metrics()
except sqlite3.Error as error:
    st.error(f"Could not load dashboard metrics: {error}")
    st.stop()

metric1, metric2, metric3 = st.columns(3)
metric1.metric("Active guest sessions", active_guests)
metric2.metric("Verifications today", verified_today)
metric3.metric("Pending table requests", pending_tables)

st.divider()


# ------------------------------------------------------------
# 6. MAIN TABS
# ------------------------------------------------------------

verify_tab, records_tab, analytics_tab, tables_tab = st.tabs([
    "Access Verification",
    "Verification Records",
    "📊 Analytics Dashboard",
    "Table Requests"
])


# ------------------------------------------------------------
# TAB 1 — ACCESS VERIFICATION
# ------------------------------------------------------------

with verify_tab:
    st.subheader("Passenger access verification")
    st.write(
        "First confirm the passenger's entitlement using the authorised "
        "Visa or Mastercard benefit process. Then record the result here."
    )

    with st.form("access_verification_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            booking_ref = st.text_input(
                "Booking reference *",
                placeholder="Example: DEMO1001"
            )

            card_program = st.selectbox(
                "Card programme *",
                ["Visa", "Mastercard"]
            )
            
            benefit_profile = st.selectbox(
                    "Demo benefit profile *",
                    list(CARD_BENEFIT_RULES.keys()),
                    format_func=lambda key: CARD_BENEFIT_RULES[key]["label"]
                )
            
            verification_method = st.radio(
                "How was access checked? *",
                ["QR checked externally", "Manual card check"],
                help=(
                    "QR checked externally means staff scanned or checked "
                    "the provider's QR through its authorised process. "
                    "This app does not scan or validate that QR."
                )
            )
            notification_channel = st.selectbox(
                            "Notification channel",
                            ["Email", "SMS", "Both"],
                            help="Choose how the passenger will receive the access result."
                        )

        with col2:
            cardholder_name = st.text_input(
                "Cardholder name (optional)",
                placeholder="As confirmed by authorised process"
            )

            guest_count = st.number_input(
                "Number of accompanying guests",
                min_value=0,
                max_value=10,
                value=0,
                step=1
            )

            verification_reference = st.text_input(
                "Verification reference (optional)",
                placeholder="Use a non-sensitive confirmation reference"
            )

            email = st.text_input(
                "Passenger email (optional)",
                placeholder="passenger@example.com"
            )

            mobile = st.text_input(
                "Passenger mobile (optional)",
                placeholder="+971 50 123 4567"
            )
            verified_by = st.text_input(
                        "Reception staff name or staff ID *",
                        placeholder="Example: STAFF001"
            )

            

       

        st.markdown("**Staff confirmation**")
        staff_confirmed = st.checkbox(
            "I have checked the passenger's eligibility and guest allowance "
            "using the authorised provider process, including where access is rejected."
        )



        notification_consent = st.checkbox(
            "The passenger has agreed to receive this access result by the selected contact method."
        )

        st.caption(
            "Never enter a full card number, CVV, PIN, password or "
            "screenshot containing sensitive payment information."
        )

        submitted = st.form_submit_button(
            "Confirm Verification & Register Guest",
            type="primary",
            use_container_width=True
        )
        

    if submitted:
        if not staff_confirmed:
            st.error(
                "Please confirm that eligibility was checked through "
                "the authorised provider process."
            )
        else:
            try:
                status, message, notification_result = record_verified_guest(
                    booking_ref=booking_ref,
                    card_program=card_program,
                    verification_method=verification_method,
                    verification_reference=verification_reference,
                    cardholder_name=cardholder_name,
                    guest_count=guest_count,
                    benefit_profile=benefit_profile,
                    verified_by=verified_by,
                    email=email,
                    mobile=mobile,
                    notification_channel=notification_channel,
                    notification_consent=notification_consent
                )

                if status == "Rejected":
                    st.error("ACCESS VERIFICATION REJECTED")
                    st.warning(message)
                    st.info(
                        "The rejected attempt has been saved in Verification Records. "
                        "No active guest session was created."
                    )
                    st.caption(notification_result)
                else:
                    st.success(
                        f"Guest session for {booking_ref.strip().upper()} "
                        "has been registered successfully."
                    )
                    st.info(
                        "The verification record and active guest session "
                        "have been saved in the LoungeV2 database."
                    )
                    st.caption(notification_result)
            except (ValueError, sqlite3.Error) as error:
                st.error(str(error))


# ------------------------------------------------------------
# TAB 2 — VERIFICATION RECORDS
# ------------------------------------------------------------

with records_tab:
    st.subheader("Recent access verification records")

    try:
        records = get_recent_verifications()

        if records:
            st.caption(
                "Verified attempts create guest sessions. Rejected attempts are "
                "stored for audit visibility but do not create guest sessions."
            )
            display_records = []

            for row in records:
                record = dict(row)

                profile = record["benefit_profile"]
                rules = CARD_BENEFIT_RULES.get(profile, {})

                record["benefit_profile"] = rules.get(
                    "label", profile
                )

                record["max_guest_allowance"] = rules.get(
                    "max_guests", "Unknown"
                )

                display_records.append(record)

            st.dataframe(
                display_records,
                hide_index=True,
                width="stretch"
            )

        else:
            st.info(
                "No access verification records have been created yet."
            )

    except sqlite3.Error as error:
        st.error(
            f"Could not load verification records: {error}"
        )


# --------------------------------------------------
# TAB 3 - ANALYTICS DASHBOARD
# --------------------------------------------------

with analytics_tab:
    st.subheader("📊 Lounge Analytics Dashboard")

    status_data, card_data, daily_data, guest_data = get_analytics_data()

    col1, col2, col3 = st.columns(3)

    total_verifications = sum(row["total"] for row in status_data)
    verified_count = sum(
        row["total"]
        for row in status_data
        if row["verification_status"] == "Verified"
    )
    rejected_count = sum(
        row["total"]
        for row in status_data
        if row["verification_status"] == "Rejected"
    )

    with col1:
        st.metric("Total Verifications", total_verifications)

    with col2:
        st.metric("Verified", verified_count)

    with col3:
        st.metric("Rejected", rejected_count)

    st.divider()

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("### Verification Status")

        if status_data:
            status_chart = {
                "Status": [row["verification_status"] for row in status_data],
                "Total": [row["total"] for row in status_data],
            }

            st.bar_chart(status_chart, x="Status", y="Total")

    with chart_col2:
        st.markdown("### Card Programme")

        if card_data:
            card_chart = {
                "Card Programme": [row["card_program"] for row in card_data],
                "Total": [row["total"] for row in card_data],
            }

            st.bar_chart(card_chart, x="Card Programme", y="Total")

    st.divider()

    st.markdown("### 📈 Daily Verification Trend")

    if daily_data:
        daily_chart = {
            "Date": [row["day"] for row in daily_data],
            "Verifications": [row["total"] for row in daily_data],
        }

        st.line_chart(daily_chart, x="Date", y="Verifications")

    st.divider()

    st.markdown("### 👥 Accompanying Guest Distribution")

    if guest_data:
        guest_chart = {
            "Guest Count": [str(row["guest_count"]) for row in guest_data],
            "Verification Count": [row["total"] for row in guest_data],
        }

        st.bar_chart(guest_chart, x="Guest Count", y="Verification Count")

# ------------------------------------------------------------
# TAB 4 — TABLE REQUESTS
# ------------------------------------------------------------


with tables_tab:
    st.subheader("Pending table requests")

    try:
        requests = get_table_requests()

        if requests:
            for request in requests:
                request_id = request["id"]
                booking_ref = request["booking_ref"]
                party_size = request["party_size"]

                st.divider()

                st.write(f"**Booking:** {booking_ref}")
                st.write(f"**Guests:** {party_size}")

                with get_connection() as connection:
                    available_tables = connection.execute("""
                        SELECT id, table_number, capacity
                        FROM lounge_tables
                        WHERE status = 'Available'
                          AND capacity >= ?
                        ORDER BY capacity, table_number
                    """, (party_size,)).fetchall()

                if not available_tables:
                    st.warning(
                        "No suitable available tables for this request."
                    )
                    continue

                table_options = {
                    f"{table['table_number']} "
                    f"(Capacity: {table['capacity']})": table["id"]
                    for table in available_tables
                }

                selected_label = st.selectbox(
                    "Select a table",
                    list(table_options.keys()),
                    key=f"table_select_{request_id}"
                )

                if st.button(
                    "Assign Table",
                    key=f"assign_table_{request_id}"
                ):
                    selected_table_id = table_options[selected_label]

                    try:
                        with get_connection() as connection:
                            connection.execute("BEGIN IMMEDIATE")

                            current_request = connection.execute("""
                                SELECT reservation_status
                                FROM table_reservations
                                WHERE id = ?
                            """, (request_id,)).fetchone()

                            current_table = connection.execute("""
                                SELECT status, capacity
                                FROM lounge_tables
                                WHERE id = ?
                            """, (selected_table_id,)).fetchone()

                            if (
                                not current_request
                                or current_request["reservation_status"] != "Requested"
                            ):
                                raise ValueError(
                                    "This request is no longer pending."
                                )

                            if (
                                not current_table
                                or current_table["status"] != "Available"
                                or current_table["capacity"] < party_size
                            ):
                                raise ValueError(
                                    "This table is no longer available."
                                )

                            connection.execute("""
                                INSERT INTO table_assignments (
                                    reservation_id,
                                    table_id
                                )
                                VALUES (?, ?)
                            """, (request_id, selected_table_id))

                            connection.execute("""
                                UPDATE lounge_tables
                                SET status = 'Reserved'
                                WHERE id = ?
                            """, (selected_table_id,))

                            connection.execute("""
                                UPDATE table_reservations
                                SET reservation_status = 'Assigned'
                                WHERE id = ?
                            """, (request_id,))

                        st.success(
                            f"Table {selected_label} assigned to {booking_ref}."
                        )
                        st.rerun()

                    except (sqlite3.Error, ValueError) as error:
                        st.error(f"Assignment failed: {error}")

        else:
            st.success("There are no pending table requests.")

    except sqlite3.Error as error:
        st.error(f"Could not load table requests: {error}")



# ------------------------------------------------------------
# 7. FOOTER
# ------------------------------------------------------------

st.divider()
st.caption(
    "LoungeV2 Smart Lounge · Independent Learning Prototype · "
    "Not an official LoungeV2, Visa or Mastercard system."
)
