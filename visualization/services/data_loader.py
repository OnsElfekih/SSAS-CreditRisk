
import streamlit as st

from services.ssas_connection import execute_mdx
from services.data_processing import prepare_dataframe


@st.cache_data(ttl=300, show_spinner=False)
def load_data(query):
    return prepare_dataframe(
        execute_mdx(query)
    )
