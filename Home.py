import streamlit as st

st.set_page_config(
    page_title="My Personal Dashboard",
    page_icon="🌸",
    layout="wide"
)

st.title("✨ Твой день начинается здесь!")
st.write("Погода, заметки и полезные инструменты — всё в одном месте.")

st.divider()

st.subheader("📌 Мои разделы")

col1, col2, col3 = st.columns(3)

with col1:
    with st.container(border=True):
        st.subheader("🌤️ Weather")
        st.write("Узнавай прогноз погоды и получай полезные советы.")
        st.page_link("pages/1_Weather.py", label="Открыть Weather")

with col2:
    with st.container(border=True):
        st.subheader("📝 Notes")
        st.write("Записывай свои планы, задачи и важные заметки.")
        st.page_link("pages/2_Notes.py", label="Открыть Notes")

with col3:
    with st.container(border=True):
        st.subheader("📊 Model")
        st.write("Изучай данные и работай с моделями машинного обучения.")
        st.page_link("pages/3_Model.py", label="Открыть Model")

st.divider()

st.caption("🌸 My Personal Dashboard")
