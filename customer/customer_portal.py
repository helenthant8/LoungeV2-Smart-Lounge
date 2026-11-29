import html
import streamlit as st
from database import get_connection


# ==========================================
# 1. DATABASE FUNCTIONS
# ==========================================

def get_qr_information(token):
    """Return active QR information, or None if no token is supplied."""
    if not token:
        return None

    with get_connection() as connection:
        return connection.execute(
            """
            SELECT qr_type, table_id
            FROM qr_codes
            WHERE token = ?
              AND is_active = 1
            """,
            (token,)
        ).fetchone()


def get_active_guest(booking_ref):
    """Find the latest active guest session for a booking reference."""
    if not booking_ref:
        return None

    with get_connection() as connection:
        return connection.execute(
            """
            SELECT id, booking_ref
            FROM guest_sessions
            WHERE booking_ref = ?
              AND session_status = 'Active'
            ORDER BY id DESC
            LIMIT 1
            """,
            (booking_ref.strip().upper(),)
        ).fetchone()


def get_available_tables():
    with get_connection() as connection:
        return connection.execute(
            """
            SELECT table_number, capacity
            FROM lounge_tables
            WHERE status = 'Available'
            ORDER BY table_number
            """
        ).fetchall()


def get_menu_items():
    with get_connection() as connection:
        return connection.execute(
            """
            SELECT item_name, category, price
            FROM fb_menu_items
            WHERE is_available = 1
            ORDER BY category, item_name
            """
        ).fetchall()


def submit_table_request(guest_id, party_size):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO table_reservations (
                guest_session_id,
                party_size,
                reservation_status
            )
            VALUES (?, ?, 'Requested')
            """,
            (guest_id, party_size)
        )


def submit_service_request(guest_id, table_id, request_type):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO service_requests (
                guest_session_id,
                table_id,
                request_type,
                request_status
            )
            VALUES (?, ?, ?, 'New')
            """,
            (guest_id, table_id, request_type)
        )


# ==========================================
# 2. CUSTOMER PORTAL
# ==========================================

def render_customer_portal(qr_token=None):

    # --------------------------------------
    # VALIDATE QR CODE
    # --------------------------------------

    qr_information = get_qr_information(qr_token)

    if qr_token and not qr_information:
        st.error("This QR code is invalid or inactive.")
        return

    table_id = None
    table_number = None

    if qr_information and qr_information["qr_type"] == "table":
        table_id = qr_information["table_id"]

        with get_connection() as connection:
            table = connection.execute(
                """
                SELECT table_number
                FROM lounge_tables
                WHERE id = ?
                """,
                (table_id,)
            ).fetchone()

        if not table:
            st.error("Table information could not be found.")
            return

        table_number = table["table_number"]

    # --------------------------------------
    # CUSTOMER WELCOME
    # IMPORTANT: This block must not be inside
    # the table-QR condition.
    # --------------------------------------

    welcome_html = """
    <section class="marhaba-hero">
        <div class="marhaba-eyebrow">WELCOME TO MARHABA</div>
        <h1>YOUR LOUNGE,<br>YOUR WARMTH.</h1>
        <p>
            Discover dining, reserve your table and enjoy
            a more seamless lounge experience.
        </p>
    </section>
    """

    st.markdown(
        """
        <style>
        .marhaba-hero {
            padding: 34px 36px;
            border-radius: 20px;
            background: linear-gradient(120deg, #ED1164 0%, #B90B50 100%);
            color: #FFFFFF;
            margin: 10px 0 24px 0;
            box-shadow: 0 12px 32px rgba(237, 17, 100, 0.16);
        }
        .marhaba-eyebrow {
            color: #FFFFFF;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 2px;
            margin-bottom: 12px;
        }
        .marhaba-hero h1 {
            color: #FFFFFF !important;
            font-family: Inter, Arial, sans-serif;
            font-size: clamp(32px, 5vw, 52px);
            font-weight: 700;
            line-height: 1.08;
            margin: 0 0 14px 0;
        }
        .marhaba-hero p {
            color: #FFFFFF !important;
            font-size: 16px;
            line-height: 1.65;
            max-width: 680px;
            margin: 0;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.markdown(welcome_html, unsafe_allow_html=True)

    # --------------------------------------
    # QR STATUS
    # --------------------------------------

    if table_number:
        st.success(
            f"Table QR recognised — you are viewing Table {table_number}."
        )
    elif qr_information:
        st.success("Lounge QR recognised. Welcome!")
    else:
        st.info(
            "Preview mode: Scan a valid lounge or table QR code "
            "to open the relevant customer experience."
        )

    # --------------------------------------
    # GUEST SESSION
    # --------------------------------------

    st.subheader("Your Guest Session")

    booking_ref = st.text_input(
        "Booking reference",
        placeholder="Enter your booking reference",
        key="customer_booking_ref"
    ).strip().upper()

    guest = get_active_guest(booking_ref) if booking_ref else None

    if guest:
        st.success("Your registered guest session is active.")
    elif booking_ref:
        st.warning(
            "No active guest session was found. "
            "Please contact Reception to verify your access."
        )
    else:
        st.caption(
            "An active guest session is required to submit requests."
        )

    st.divider()

    # --------------------------------------
    # QUICK ACCESS CARDS
    # --------------------------------------

    st.subheader("Explore Lounge Services")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="service-card">
                <div class="service-icon">🍽️</div>
                <b>Dining</b>
                <p>Explore food and beverages.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="service-card">
                <div class="service-icon">🪑</div>
                <b>Table Booking</b>
                <p>Check availability and request a table.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="service-card">
                <div class="service-icon">🙋</div>
                <b>Assistance</b>
                <p>Request help from our team.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown(
        """
        <style>
        .service-card {
            border: 1px solid rgba(237, 17, 100, 0.55);
            border-radius: 14px;
            padding: 18px;
            min-height: 142px;
            background: rgba(128, 128, 128, 0.06);
        }
        .service-icon {
            font-size: 28px;
            margin-bottom: 8px;
        }
        .service-card p {
            font-size: 13px;
            opacity: 0.78;
            margin: 7px 0 0 0;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # --------------------------------------
    # FOOD AND BEVERAGE MENU
    # --------------------------------------

    st.subheader("🍽️ Food & Beverage")

    menu_items = get_menu_items()

    if menu_items:
        menu_columns = st.columns(2)

        for index, item in enumerate(menu_items):
            with menu_columns[index % 2]:
                category = html.escape(str(item["category"]))
                item_name = html.escape(str(item["item_name"]))

                try:
                    price_text = f"AED {float(item['price']):.2f}"
                except (TypeError, ValueError):
                    price_text = "Price unavailable"

                st.markdown(
                    f"""
                    <div class="menu-card">
                        <div class="menu-category">{category}</div>
                        <div class="menu-name">{item_name}</div>
                        <div class="menu-price">{price_text}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        st.markdown(
            """
            <style>
            .menu-card {
                background: rgba(128, 128, 128, 0.07);
                border: 1px solid rgba(128, 128, 128, 0.24);
                border-radius: 12px;
                padding: 16px;
                margin-bottom: 12px;
            }
            .menu-category {
                color: #ED1164;
                font-size: 12px;
                font-weight: 700;
            }
            .menu-name {
                font-size: 17px;
                font-weight: 650;
                margin-top: 6px;
            }
            .menu-price {
                font-size: 13px;
                margin-top: 7px;
                opacity: 0.8;
            }
            </style>
            """,
            unsafe_allow_html=True
        )
    else:
        st.info("Our F&B menu will be available here soon.")

    st.divider()

    # --------------------------------------
    # LOUNGE FACILITIES
    # --------------------------------------

    st.subheader("🛋️ Lounge Facilities")

    facility_col1, facility_col2 = st.columns(2)

    with facility_col1:
        st.markdown("**🛏️ Sleeping Beds**")
        st.caption("Rest and relaxation facilities.")

    with facility_col2:
        st.markdown("**🚿 Shower Facilities**")
        st.caption("Refresh during your journey.")

    st.caption(
        "Contact Reception to confirm facility availability."
    )

    st.divider()

    # --------------------------------------
    # TABLE AVAILABILITY
    # --------------------------------------

    st.subheader("🪑 Table Availability")

    tables = get_available_tables()

    if tables:
        st.metric("Tables currently available", len(tables))

        st.dataframe(
            [dict(table) for table in tables],
            hide_index=True,
            width="stretch"
        )
    else:
        st.warning("No tables are currently available.")

    # --------------------------------------
    # TABLE RESERVATION
    # --------------------------------------

    st.subheader("Reserve Your Table")

    if guest:
        with st.form("table_reservation_form"):
            party_size = st.number_input(
                "Number of guests",
                min_value=1,
                max_value=30,
                value=2,
                step=1
            )

            submitted_table = st.form_submit_button(
                "Request a Table",
                use_container_width=True
            )

        if submitted_table:
            submit_table_request(
                guest["id"],
                int(party_size)
            )
            st.success(
                "Your reservation request has been sent to Reception."
            )
    else:
        st.info(
            "Please register your guest session through Reception "
            "before requesting a table."
        )

    st.divider()

    # --------------------------------------
    # REQUEST ASSISTANCE
    # --------------------------------------

    st.subheader("🙋 How Can We Help You?")

    if guest:
        with st.form("customer_assistance_form"):
            request_type = st.selectbox(
                "Select a service",
                [
                    "General Assistance",
                    "F&B Service",
                    "Facility Assistance"
                ]
            )

            submitted_assistance = st.form_submit_button(
                "Send Request",
                use_container_width=True
            )

        if submitted_assistance:
            assigned_table_id = None

            if table_id is not None:
                with get_connection() as connection:
                    assignment = connection.execute(
                        """
                        SELECT ta.table_id
                        FROM table_assignments ta
                        JOIN table_reservations tr
                            ON tr.id = ta.reservation_id
                        WHERE tr.guest_session_id = ?
                          AND ta.table_id = ?
                        LIMIT 1
                        """,
                        (guest["id"], table_id)
                    ).fetchone()

                if not assignment:
                    st.error(
                        "This table is not assigned to your guest session. "
                        "Please contact Reception."
                    )
                    return

                assigned_table_id = table_id

            submit_service_request(
                guest["id"],
                assigned_table_id,
                request_type
            )

            st.success("Your request has been sent to our team.")
    else:
        st.info(
            "An active guest session is required to request assistance."
        )

    # --------------------------------------
    # FOOTER
    # --------------------------------------

    st.divider()
    st.caption(
        "Marhaba Smart Lounge | Independent Learning Prototype"
    )
