import streamlit as st
from scripts.database import ensure_database, CSV_PATH, DB_PATH
from scripts import texts
from scripts.analysis import fraud_rate_by_make, get_overview_stats
from scripts.analysis import get_overview_stats, fraud_rate_by
from scripts.plots import bar_fraud_rate, barh_fraud_rate
from streamlit_option_menu import option_menu

st.set_page_config(page_title=texts.PAGE_TITLE, layout="wide")

# Build the database on first run; show a friendly error if the dataset is missing
def load_DB():
    try:
        if DB_PATH.exists():
            # dont show spinner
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


# --- Left sidebar navigation ---
with st.sidebar:
    page = option_menu(
        menu_title="Fraud Dashboard",
        options=texts.TAB_LABELS,
        icons=["speedometer2", "exclamation-triangle", "bar-chart", "graph-up"],
        menu_icon="shield-check",
        default_index=0,
        styles={
            "container": {"padding": "6px", "background-color": "transparent"},
            "menu-title": {"font-size": "17px", "font-weight": "600"},
            "icon": {"color": "#185fa5", "font-size": "16px"},
            "nav-link": {"font-size": "15px", "text-align": "left", "margin": "3px",
                        "--hover-color": "#eef3fb"},
            "nav-link-selected": {"background-color": "#185fa5", "color": "white"},

        },
    )

kpis = get_overview_stats()
if page == "Overview":
    col1, col2, col3, col4 = st.columns(4)
    col1.metric(texts.KPI_TOTAL, f"{kpis['total']:,}")
    col2.metric(texts.KPI_FRAUD, f"{kpis['frauds']:,}")
    col3.metric(texts.KPI_RATE, f"{kpis['fraud_rate']:.1f}%")
    col4.metric(texts.KPI_MAKES, kpis["n_makes"])
    st.caption(texts.OVERVIEW_CAPTION)
elif page == "Fraud drivers":
    rate = kpis["fraud_rate"]          # the 6% baseline, reused for all

    c1, c2 = st.columns(2)
    with c1:
        st.pyplot(bar_fraud_rate(fraud_rate_by("fault"), texts.CHART_FAULT, baseline=rate),
                  use_container_width=True)
        st.pyplot(bar_fraud_rate(fraud_rate_by("base_policy"), texts.CHART_BASE_POLICY, baseline=rate),
                  use_container_width=True)
        st.pyplot(barh_fraud_rate(fraud_rate_by_make(min_claims=100), texts.CHART_MAKE, baseline=rate),
              use_container_width=True)
        st.pyplot(bar_fraud_rate(fraud_rate_by("age_of_policyholder"), texts.CHART_AGE_BAND, baseline=rate),
                  use_container_width=True)
    with c2:
        st.pyplot(bar_fraud_rate(fraud_rate_by("vehicle_category"), texts.CHART_VEHICLE, baseline=rate),
                  use_container_width=True)
        st.pyplot(bar_fraud_rate(fraud_rate_by("accident_area"), texts.CHART_AREA, baseline=rate),
                  use_container_width=True)
        st.pyplot(bar_fraud_rate(fraud_rate_by("past_number_of_claims"), texts.CHART_PAST_CLAIMS, baseline=rate),
                  use_container_width=True)

elif page == "Distributions":
    st.info(texts.PLACEHOLDER_DIST)

elif page == "Trends":
    st.info(texts.PLACEHOLDER_TRENDS)
    st.info(texts.PLACEHOLDER_TRENDS)