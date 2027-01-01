import streamlit as st
from scripts.database import ensure_database, CSV_PATH, DB_PATH
from scripts import texts
from scripts.analysis import age_by_fraud, counts_by, fraud_rate_by_make, fraud_rate_by_month, fraud_vs_genuine, get_accident_areas, get_filtered_years, get_overview_stats, get_vehicle_category
from scripts.analysis import get_overview_stats, fraud_rate_by
from scripts.plots import age_histogram, bar_fraud_rate, barh_fraud_rate, fraud_vs_genuine_bar, line_fraud_rate, stacked_counts
from streamlit_option_menu import option_menu
from scripts.analysis import fraud_rate_pivot
from scripts.plots import heatmap_fraud_rate
st.set_page_config(page_title=texts.PAGE_TITLE, layout="wide")
from scripts.risk import build_scorer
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
        icons=["speedometer2", "exclamation-triangle", "bar-chart", "graph-up","clipboard-check"],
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
    st.markdown("### Filters")
    f_year = st.selectbox("Year", ["All"]+get_filtered_years())
    f_area = st.selectbox("Accident area", ["All"] + get_accident_areas())
    f_vehicle = st.selectbox("Vehicle category", ["All"] + get_vehicle_category())
filters = {
    "year": f_year,
    "accident_area": f_area,
    "vehicle_category": f_vehicle,
}
kpis = get_overview_stats(filters)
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
        st.pyplot(bar_fraud_rate(fraud_rate_by("fault",filters), texts.CHART_FAULT, baseline=rate),
                  use_container_width=True)
        st.pyplot(bar_fraud_rate(fraud_rate_by("base_policy",filters), texts.CHART_BASE_POLICY, baseline=rate),
                  use_container_width=True)
        st.pyplot(bar_fraud_rate(fraud_rate_by("age_of_policyholder",filters), texts.CHART_AGE_BAND, baseline=rate),
                  use_container_width=True)
        st.pyplot(barh_fraud_rate(fraud_rate_by_make(min_claims=100,filters=filters), texts.CHART_MAKE, baseline=rate),
              use_container_width=True)
    with c2:
        st.pyplot(bar_fraud_rate(fraud_rate_by("vehicle_category",filters), texts.CHART_VEHICLE, baseline=rate),
                  use_container_width=True)
        # st.pyplot(bar_fraud_rate(fraud_rate_by("accident_area"), texts.CHART_AREA, baseline=rate),
        #           use_container_width=True)
        st.pyplot(stacked_counts(counts_by("base_policy",filters), texts.CHART_COUNTS),
                  use_container_width=True)
        st.pyplot(heatmap_fraud_rate(fraud_rate_pivot("fault", "vehicle_category",filters), texts.CHART_HEATMAP),
                  use_container_width=True)
        st.pyplot(bar_fraud_rate(fraud_rate_by("past_number_of_claims",filters), texts.CHART_PAST_CLAIMS, baseline=rate),
                  use_container_width=True)

elif page == "Distributions":
    c1, c2 = st.columns(2)
    with c1:
        st.pyplot(age_histogram(age_by_fraud(filters), texts.CHART_AGE_HIST),
                  use_container_width=True)
    with c2:
        st.pyplot(fraud_vs_genuine_bar(fraud_vs_genuine(filters), texts.CHART_FRAUD_GENUINE),
                use_container_width=True)

elif page == "Trends":
    left, _ = st.columns([2, 1])        # keep the line a sensible width
    with left:
        st.pyplot(line_fraud_rate(fraud_rate_by_month(filters), texts.CHART_MONTH, baseline=kpis["fraud_rate"]),
                  use_container_width=True)
elif page == "Risk Check":
    st.subheader(texts.RISK_TITLE)
    st.caption(texts.RISK_CAPTION)

    scorer = build_scorer()                      

    with st.form("risk_form"):
        claimSelected = {}
        col_a, col_b = st.columns(2)
        for i, factor in enumerate(scorer.factors):
            target = col_a if i % 2 == 0 else col_b
            with target:
                claimSelected[factor.name] = st.selectbox(
                    factor.label,
                    list(factor.points_table.keys()),
                )
        submitted = st.form_submit_button(texts.RISK_BUTTON)

    if submitted:
        total, level, breakdown = scorer.assess(claimSelected)

        # Colored verdict
        if level == "High":
            st.error(f"🔴 High risk — score {total}/9")
        elif level == "Medium":
            st.warning(f"🟠 Medium risk — score {total}/9")
        else:
            st.success(f"🟢 Low risk — score {total}/9")

        # Explain the score
        st.markdown("**What drove the score:**")
        for label, value, points in breakdown:
            st.write(f"- {label}: **{value}** → +{points}")