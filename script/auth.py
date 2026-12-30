"""Sign up and log in for the dashboard."""
import datetime
import hashlib
import hmac
import os
import sqlite3

import streamlit as st

DB_PATH = "data/users.db"


def connect():
    """Open the users database and create the table if needed."""
    connection = sqlite3.connect(DB_PATH)
    connection.execute("CREATE TABLE IF NOT EXISTS accounts "
                       "(email TEXT PRIMARY KEY, name TEXT, surname TEXT, "
                       "birth_date TEXT, salt BLOB, password_hash BLOB)")
    return connection


def hash_password(password, salt):
    """Turn a password into a code that cannot be read back."""
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)


def sign_up(name, surname, birth_date, email, password):
    """Create a new account. Return (success, message)."""
    if not name or not surname or birth_date is None:
        return False, "Please fill in name, surname and date of birth."
    if "@" not in email or "." not in email.split("@")[-1]:
        return False, "Please enter a valid email."
    if len(password) < 8:
        return False, "The password needs at least 8 characters."

    salt = os.urandom(16)
    connection = connect()
    try:
        with connection:
            connection.execute("INSERT INTO accounts VALUES (?, ?, ?, ?, ?, ?)",
                               (email, name, surname, birth_date.isoformat(),
                                salt, hash_password(password, salt)))
    except sqlite3.IntegrityError:
        return False, "This email is already registered. Please log in."
    finally:
        connection.close()
    return True, "Account created. Now open the Log in tab."


def check_login(email, password):
    """Return the user's name if email and password are correct, else None."""
    connection = connect()
    row = connection.execute("SELECT name, salt, password_hash FROM accounts WHERE email = ?",
                             (email,)).fetchone()
    connection.close()
    if row is None:
        return None
    name, salt, saved_hash = row
    if hmac.compare_digest(saved_hash, hash_password(password, salt)):
        return name
    return None


def log_out():
    """Forget the current user."""
    del st.session_state["user_name"]


def require_login():
    """Show the login page and stop the app until the user is logged in."""
    if "user_name" in st.session_state:
        st.sidebar.subheader(f"Welcome, {st.session_state['user_name']}!")
        st.sidebar.button("Log out", on_click=log_out)
        return

    st.title("📦 Olist seller warnings")
    login_tab, signup_tab = st.tabs(["Log in", "Sign up"])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email").strip().lower()
            password = st.text_input("Password", type="password", key="login_password")
            if st.form_submit_button("Log in"):
                name = check_login(email, password)
                if name:
                    st.session_state["user_name"] = name
                    st.rerun()
                else:
                    st.error("Wrong email or password. New here? Use Sign up.")

    with signup_tab:
        with st.form("signup_form"):
            name = st.text_input("Name", key="signup_name").strip()
            surname = st.text_input("Surname", key="signup_surname").strip()
            birth_date = st.date_input("Date of birth", value=None,
                                       min_value=datetime.date(1900, 1, 1),
                                       max_value=datetime.date.today(),
                                       key="signup_birth_date", format="DD/MM/YYYY")
            email = st.text_input("Email", key="signup_email").strip().lower()
            password = st.text_input("Password (8+ characters)", type="password", key="signup_password")
            repeat = st.text_input("Repeat password", type="password", key="signup_repeat")
            if st.form_submit_button("Sign up"):
                if password != repeat:
                    st.error("The two passwords are different.")
                else:
                    success, message = sign_up(name, surname, birth_date, email, password)
                    if success:
                        st.success(message)
                    else:
                        st.error(message)

    st.stop()