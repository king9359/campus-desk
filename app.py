import sys
import streamlit as st
import board

st.set_page_config(page_title="Campus Desk", page_icon=":material/search:")
st.badge("LOST & FOUND", color="blue")
st.title("Campus Desk")
st.caption("Use invented items only. Leave out names, IDs and contact details.")

save = "--save" in sys.argv
if "db" not in st.session_state:
    st.session_state.db = board.connect(save)
db = st.session_state.db
if save:
    st.info("Local practice • Reports are saved in campus.db.")
else:
    st.info("Demo • This tab has its own board. Refreshing resets it.")

places = ["Library", "Canteen", "Lab", "Main gate", "Other"]
with st.form("report", clear_on_submit=True):
    left, right = st.columns(2)
    kind = left.selectbox("Report type", ["Lost", "Found"])
    place = right.selectbox("Location", places)
    item = st.text_input("Item", max_chars=60, placeholder="Blue bottle")
    post = st.form_submit_button("Post report", type="primary")

if post:
    if item.strip():
        board.add(db, kind, item, place)
        st.success("Posted. Look in Open with matching filters.")
    else:
        st.warning("Enter an item name. Spaces alone do not count.")

st.subheader("Find a report")
term = st.text_input("Search item names", max_chars=60)
left, right = st.columns(2)
choice = left.selectbox("Show", ["All", "Lost", "Found"])
view = right.selectbox("Status", ["Open", "Resolved"])
closed = int(view == "Resolved")
results = board.search(db, term, choice, closed)
st.caption(f"Matching reports • {len(results)}")
if not results:
    st.info("No matches. Post a report or change your filters.")

for number, kind, item, place in results:
    with st.container(border=True):
        st.badge(kind, color="orange" if kind == "Lost" else "green")
        st.text(f"#{number}   {item}   •   {place}")
        action = "Reopen" if closed else "Mark returned"
        if st.button(action, key=f"status_{number}"):
            board.set_status(db, number, 1 - closed)
            st.rerun()
        if closed:
            confirm = st.checkbox("Allow deletion", key=f"ok_{number}")
            if confirm and st.button("Delete", key=f"delete_{number}"):
                board.remove(db, number)
                st.rerun()
