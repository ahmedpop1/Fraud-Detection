import streamlit as st
from scripts.database import ensure_database, CSV_PATH, DB_PATH
from scripts import texts

st.set_page_config(page_title=texts.PAGE_TITLE, layout="wide")

# Build the database on first run; show a friendly error if the dataset is missing
def load_DB():
    try:
        if DB_PATH.exists():
            ensure_database()           
        else:
            with st.spinner(texts.BUILDING_DB):
                ensure_database()       
    except FileNotFoundError:
        st.error(texts.dataset_missing(CSV_PATH.name))
        st.stop()

load_DB()


st.title(texts.APP_TITLE)
st.toast(texts.db_ready(DB_PATH.name), icon="✅")