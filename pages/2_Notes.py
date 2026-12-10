import sqlite3
from contextlib import closing
from pathlib import Path

import streamlit as st

DB_PATH = Path("data/notes.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

CATEGORIES = ["Учёба", "Работа", "Личное", "Другое"]


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    with closing(get_conn()) as conn, conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                body TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                category TEXT DEFAULT 'Другое',
                completed INTEGER DEFAULT 0
            )"""
        )

        columns = [
            row[1] for row in conn.execute("PRAGMA table_info(notes)")
        ]

        if "category" not in columns:
            conn.execute(
                "ALTER TABLE notes ADD COLUMN category TEXT DEFAULT 'Другое'"
            )

        if "completed" not in columns:
            conn.execute(
                "ALTER TABLE notes ADD COLUMN completed INTEGER DEFAULT 0"
            )


def add_note(title, body, category):
    with closing(get_conn()) as conn, conn:
        conn.execute(
            "INSERT INTO notes (title, body, category) VALUES (?, ?, ?)",
            (title, body, category)
        )


def load_notes():
    with closing(get_conn()) as conn:
        return conn.execute(
            """SELECT id, title, body, created_at, category, completed
            FROM notes ORDER BY id DESC"""
        ).fetchall()


def delete_note(note_id):
    with closing(get_conn()) as conn, conn:
        conn.execute(
            "DELETE FROM notes WHERE id = ?",
            (note_id,)
        )


def update_status(note_id):
    completed = int(st.session_state[f"done_{note_id}"])

    with closing(get_conn()) as conn, conn:
        conn.execute(
            "UPDATE notes SET completed = ? WHERE id = ?",
            (completed, note_id)
        )


init_db()

st.title("📝 Мои заметки")
st.write("Планируй дела, сохраняй важные записи и отмечай выполненные задачи.")

st.divider()

st.subheader("✨ Новая заметка")

with st.form("note_form", clear_on_submit=True):
    title = st.text_input("Заголовок", placeholder="Например, подготовиться к занятиям")
    body = st.text_area("Текст заметки", placeholder="Запиши свои планы...")
    category = st.selectbox("Категория", CATEGORIES)

    submitted = st.form_submit_button("➕ Сохранить заметку", use_container_width=True)

if submitted:
    if title.strip():
        add_note(title.strip(), body, category)
        st.success("Заметка успешно сохранена!")
        st.rerun()
    else:
        st.error("Заголовок не может быть пустым.")

notes = load_notes()

total = len(notes)
completed_count = sum(note[5] for note in notes)
remaining = total - completed_count

st.divider()

st.subheader("📊 Моя статистика")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Всего заметок", total)

with col2:
    st.metric("Выполнено", completed_count)

with col3:
    st.metric("Осталось", remaining)

st.progress(completed_count / total if total else 0)

st.divider()

st.subheader("📌 Сохранённые заметки")

if notes:
    for note_id, note_title, note_body, created, category, completed in notes:
        with st.container(border=True):
            col1, col2 = st.columns([4, 1])

            with col1:
                st.markdown(f"### {'✅ ' if completed else '📝 '}{note_title}")
                st.caption(f"📂 {category} · {created}")

            with col2:
                st.checkbox(
                    "Выполнено",
                    value=bool(completed),
                    key=f"done_{note_id}",
                    on_change=update_status,
                    args=(note_id,)
                )

            if note_body:
                st.write(note_body)

            if completed:
                st.success("Задача выполнена!")

            st.button(
                "🗑️ Удалить",
                key=f"del_{note_id}",
                on_click=delete_note,
                args=(note_id,)
            )
else:
    st.info("Пока заметок нет. Создай свою первую заметку! 🌷")
