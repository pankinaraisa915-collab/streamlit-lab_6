import sqlite3
from contextlib import closing
from pathlib import Path

import streamlit as st

DB_PATH = Path("data/notes.db")
DB_PATH.parent.mkdir(exist_ok=True)


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    with closing(get_conn()) as conn, conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS notes (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   title TEXT NOT NULL,
                   body TEXT,
                   created_at TEXT DEFAULT CURRENT_TIMESTAMP)"""
        )


def add_note(title, body):
    with closing(get_conn()) as conn, conn:
        conn.execute(
            "INSERT INTO notes (title, body) VALUES (?, ?)",
            (title, body)
        )


def load_notes():
    with closing(get_conn()) as conn:
        return conn.execute(
            "SELECT id, title, body, created_at FROM notes ORDER BY id DESC"
        ).fetchall()


def delete_note(note_id):
    with closing(get_conn()) as conn, conn:
        conn.execute(
            "DELETE FROM notes WHERE id = ?",
            (note_id,)
        )


init_db()

st.title("📝 Заметки")

with st.form("note_form", clear_on_submit=True):
    title = st.text_input("Заголовок")
    body = st.text_area("Текст")
    submitted = st.form_submit_button("Сохранить")

if submitted:
    if title.strip():
        add_note(title.strip(), body)
        st.success("Заметка сохранена")
    else:
        st.error("Заголовок не может быть пустым")

st.subheader("Сохранённые заметки")

for note_id, note_title, note_body, created in load_notes():
    with st.expander(f"{note_title} — {created}"):
        st.write(note_body)
        st.button(
            "Удалить",
            key=f"del_{note_id}",
            on_click=delete_note,
            args=(note_id,)
        )