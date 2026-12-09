import streamlit as st

st.set_page_config(
    page_title="Мини-проект",
    page_icon="🌐",
    layout="wide"
)

st.title("Мой мини-проект на Streamlit")
st.write("Выберите страницу в боковом меню слева.")
st.markdown(
    """
    - **Weather** — прогноз погоды из открытого API
    - **Notes** — заметки, сохранённые в базе данных SQLite
    - **Model** — модель машинного обучения
    """
)