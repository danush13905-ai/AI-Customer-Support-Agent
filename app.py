
import streamlit as st
import sqlite3
import re
from datetime import datetime

# ---------------- CONFIGURATION ----------------

DB = "customers.db"

st.set_page_config(
    page_title="AI Customer Support Agent",
    page_icon="🤖",
    layout="wide"
)

# ---------------- DATABASE ----------------

def setup_database():
    with sqlite3.connect(DB) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id TEXT,
                role TEXT,
                message TEXT,
                created_at TEXT
            )
        """)

        # Automatically upgrade an older database
        columns = [
            row[1] for row in
            conn.execute(
                "PRAGMA table_info(conversations)"
            ).fetchall()
        ]

        if "created_at" not in columns:
            conn.execute(
                "ALTER TABLE conversations ADD COLUMN created_at TEXT"
            )

        if "customer_id" not in columns:
            conn.execute(
                "ALTER TABLE conversations ADD COLUMN customer_id TEXT"
            )

        if "role" not in columns:
            conn.execute(
                "ALTER TABLE conversations ADD COLUMN role TEXT"
            )

        if "message" not in columns:
            conn.execute(
                "ALTER TABLE conversations ADD COLUMN message TEXT"
            )

        conn.execute("""
            CREATE TABLE IF NOT EXISTS profiles (
                customer_id TEXT PRIMARY KEY,
                customer_name TEXT,
                product TEXT,
                issue TEXT
            )
        """)


def save_message(customer_id, role, message):
    with sqlite3.connect(DB) as conn:
        conn.execute("""
            INSERT INTO conversations
            (customer_id, role, message, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            customer_id,
            role,
            message,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))


def get_history(customer_id):
    with sqlite3.connect(DB) as conn:
        return conn.execute("""
            SELECT role, message
            FROM conversations
            WHERE customer_id = ?
            ORDER BY id ASC
        """, (customer_id,)).fetchall()


def get_profile(customer_id):
    with sqlite3.connect(DB) as conn:
        return conn.execute("""
            SELECT customer_name, product, issue
            FROM profiles
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()


def update_profile(customer_id, name=None, product=None, issue=None):
    with sqlite3.connect(DB) as conn:

        conn.execute("""
            INSERT OR IGNORE INTO profiles (customer_id)
            VALUES (?)
        """, (customer_id,))

        old = conn.execute("""
            SELECT customer_name, product, issue
            FROM profiles
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()

        conn.execute("""
            UPDATE profiles
            SET customer_name = ?,
                product = ?,
                issue = ?
            WHERE customer_id = ?
        """, (
            name or old[0],
            product or old[1],
            issue or old[2],
            customer_id
        ))


def count_messages(customer_id):
    with sqlite3.connect(DB) as conn:
        return conn.execute("""
            SELECT COUNT(*)
            FROM conversations
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()[0]


# ---------------- CUSTOMER MEMORY ----------------

def generate_reply(customer_id, message):

    text = message.lower()
    profile = get_profile(customer_id)

    name, product, issue = (
        profile if profile else (None, None, None)
    )

    # Remember customer name
    name_match = re.search(
        r"my name is ([a-zA-Z ]+?)(?:[.,!]|$)",
        message,
        re.IGNORECASE
    )

    if name_match:
        name = name_match.group(1).strip().title()

    # Remember purchased product
    products = [
        "laptop",
        "mobile",
        "phone",
        "tablet",
        "headphones",
        "computer",
        "charger",
        "television"
    ]

    for item in products:
        if item in text:
            product = item.title()
            break

    # Remember product issue
    if any(word in text for word in [
        "broken", "damaged", "not working",
        "faulty", "problem", "defective"
    ]):
        issue = "Product issue reported"

    update_profile(
        customer_id,
        name=name,
        product=product,
        issue=issue
    )

    # Generate support responses
    if any(word in text for word in ["hello", "hi", "hey"]):
        return (
            f"Hello {name or 'there'}! 👋 "
            "Welcome to Customer Support. "
            "How may I help you today?"
        )

    if "what is my name" in text or "remember my name" in text:
        if name:
            return f"Your name is {name}. I remember you!"
        return "I don't know your name yet. Please tell me your name."

    if (
        "what did i purchase" in text
        or "what product" in text
        or "which product" in text
    ):
        if product:
            return (
                f"You previously told me that you purchased a "
                f"{product}. 😊"
            )
        return "Please tell me which product you purchased."

    if any(word in text for word in [
        "order", "delivery", "shipping", "tracking"
    ]):
        return (
            "📦 I can help you with your order. "
            "Please provide your order ID so the support team "
            "can check the delivery status."
        )

    if any(word in text for word in [
        "refund", "return", "money back"
    ]):
        return (
            "💳 I can help you with a return or refund request. "
            "Please share your order ID and reason for the return. "
            "Refund eligibility must be confirmed by the support team."
        )

    if any(word in text for word in [
        "broken", "damaged", "not working",
        "faulty", "defective"
    ]):
        return (
            "I'm sorry to hear about this problem. "
            "Please share your order ID and explain the issue. "
            "Our support team can guide you about repair, "
            "replacement or warranty options."
        )

    if any(word in text for word in [
        "warranty", "guarantee"
    ]):
        return (
            "🛠️ Warranty support is available. "
            "Please provide your product name, purchase date "
            "and order ID so the support team can check eligibility."
        )

    if "remember" in text or "recall" in text:
        return (
            f"🧠 Customer memory:\n\n"
            f"- Name: {name or 'Not provided'}\n"
            f"- Product: {product or 'Not provided'}\n"
            f"- Issue: {issue or 'Not reported'}"
        )

    return (
        f"Thank you for contacting us"
        f"{', ' + name if name else ''}! 😊\n\n"
        "I can assist you with:\n"
        "- Order and delivery enquiries\n"
        "- Product problems\n"
        "- Returns and refunds\n"
        "- Warranty support\n\n"
        "Please provide more details so I can guide you."
    )


# ---------------- START APPLICATION ----------------

setup_database()

# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("👤 Customer Profile")

    customer_id = st.text_input(
        "Customer ID",
        value="CUST001"
    ).strip()

    if not customer_id:
        customer_id = "CUST001"

    st.success("🧠 Customer memory active")

    st.info(
        "Customer conversations are automatically "
        "saved in the SQLite database."
    )

    st.metric(
        "Total Saved Messages",
        count_messages(customer_id)
    )

    profile = get_profile(customer_id)

    st.divider()

    st.subheader("Remembered Customer Details")

    if profile:
        st.write("**Name:**", profile[0] or "Not provided")
        st.write("**Product:**", profile[1] or "Not provided")
        st.write("**Issue:**", profile[2] or "None")
    else:
        st.write("No customer details saved yet.")

    st.divider()

    st.subheader("✨ Features")

    st.write("✓ Customer memory")
    st.write("✓ Separate customer profiles")
    st.write("✓ Conversation history")
    st.write("✓ Product support")
    st.write("✓ Order assistance")
    st.write("✓ Refund guidance")
    st.write("✓ SQLite database")

    st.caption("Free offline demonstration mode")


# ---------------- MAIN CHAT INTERFACE ----------------

st.title("🤖 AI-Powered Customer Support Agent")

st.caption(
    "Intelligent customer assistance with persistent conversation memory"
)

st.divider()

st.info(
    "Welcome! Ask about your products, orders, delivery, "
    "returns or warranty."
)

# Display previous conversation
for role, message in get_history(customer_id):

    if role in ("user", "assistant"):
        with st.chat_message(role):
            st.markdown(message)


# Receive new message
prompt = st.chat_input("Ask your customer support question...")

if prompt:

    # Save customer message
    save_message(customer_id, "user", prompt)

    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate local response
    with st.chat_message("assistant"):

        with st.spinner("Checking customer memory..."):

            answer = generate_reply(customer_id, prompt)

            st.markdown(answer)

    # Save assistant response
    save_message(customer_id, "assistant", answer)

    st.rerun()


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Developed using Python | Streamlit | SQLite | "
    "Persistent Customer Memory"
)
