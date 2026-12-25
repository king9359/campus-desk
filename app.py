"""Campus Desk. Run from the folder containing both Python database modules."""
import secrets
import sys
import sqlite3

import psycopg
import streamlit as st

import board
import cloud_board

st.set_page_config(page_title="Campus Desk", page_icon=":material/search:")
st.badge("LOST & FOUND", color="blue")
st.title("Campus Desk")
st.caption("Practice with made-up items. Leave out names, IDs and contact details.")


def get_settings():
    # The original app works without a secrets file. A configured board must
    # use its actual database, even when that database is temporarily offline.
    try:
        return st.secrets.get("campus")
    except FileNotFoundError:
        return None


def forget_key():
    st.session_state.pop("entered_key", None)


def editor_access(expected_key):
    # The server checks the key on every rerun before displaying write controls.
    with st.expander("Editor access"):
        entered = st.text_input("Editor key", type="password", key="entered_key")
        ok = secrets.compare_digest(entered.encode(), expected_key.encode())
        if ok:
            st.success("Editing enabled for this session.")
            st.button("Lock editing", on_click=forget_key)
        elif entered:
            st.warning("That editor key did not match.")
        else:
            st.caption("Only the person running this demo needs the editor key.")
    return ok


def show_board(storage, db, can_edit, shared):
    if can_edit:
        places = ["Library", "Canteen", "Lab", "Main gate", "Auditorium", "Other"]
        with st.form("report", clear_on_submit=True):
            left, right = st.columns(2)
            kind = left.selectbox("Report type", ["Lost", "Found"])
            place = right.selectbox("Location", places)
            item = st.text_input("Item", max_chars=60, placeholder="Blue bottle")
            post = st.form_submit_button("Post report", type="primary")

        if post:
            if item.strip():
                storage.add(db, kind, item, place)
                st.success("Posted. Look in Open with matching filters.")
            else:
                st.warning("Enter an item name. Spaces alone do not count.")

    st.subheader("Find a report")
    if shared:
        # Streamlit runs the script again on click, so search reads fresh data.
        st.button("Refresh reports", icon=":material/refresh:")
    term = st.text_input("Search item names", max_chars=60)
    left, right = st.columns(2)
    choice = left.selectbox("Show", ["All", "Lost", "Found"])
    view = right.selectbox("Status", ["Open", "Resolved"])
    closed = int(view == "Resolved")
    results = storage.search(db, term, choice, closed)
    st.caption(f"Matching reports • {len(results)}")
    if not results:
        st.info("No matching reports. Try another search or filter.")

    for number, kind, item, place in results:
        with st.container(border=True):
            st.badge(kind, color="orange" if kind == "Lost" else "green")
            st.text(f"#{number}   {item}   •   {place}")
            if not can_edit:
                continue
            action = "Reopen" if closed else "Mark returned"
            if st.button(action, key=f"status_{number}"):
                storage.set_status(db, number, 1 - closed)
                st.rerun()
            if closed:
                confirm = st.checkbox("Allow deletion", key=f"ok_{number}")
                if confirm and st.button("Delete", key=f"delete_{number}"):
                    storage.remove(db, number)
                    st.rerun()


def main():
    settings = get_settings()
    save = "--save" in sys.argv
    if settings is not None and not save:
        url = settings.get("database_url", "")
        key = settings.get("editor_key", "")
        if not isinstance(url, str) or not url.startswith(("postgresql://", "postgres://")):
            st.error("Check database_url in the [campus] section of Streamlit Secrets.")
            return
        if not isinstance(key, str) or len(key.strip()) < 24 or key == url:
            st.error("Use a separate random editor_key of at least 24 characters in Secrets.")
            return
        st.info("Shared board • PostgreSQL • Everyone with access can read these reports.")
        edit = editor_access(key)
        if not edit:
            st.caption("Viewing only. Select Refresh reports to see recent changes.")
        show_board(cloud_board, url, can_edit=edit, shared=True)
    else:
        if "practice_db" not in st.session_state:
            st.session_state.practice_db = board.connect(save)
        if save:
            st.info("Local practice • Reports are saved in campus.db on this computer.")
        else:
            st.info("Demo • This tab has its own board. Refreshing resets it.")
        show_board(board, st.session_state.practice_db, can_edit=True, shared=False)


try:
    main()
except psycopg.errors.UndefinedTable:
    st.error("Run setup.sql in the Neon database and branch selected under Connect.")
except psycopg.errors.InsufficientPrivilege:
    st.error("Check the campus_app role and the grants in setup.sql.")
except psycopg.Error:
    # A database error can contain connection details. Do not display it to visitors.
    st.error("Could not complete the database request. Refresh before retrying. "
             "The owner can check the Neon connection and Streamlit Secrets.")
except sqlite3.Error:
    st.error("The practice database could not complete this request. Check the local file.")
