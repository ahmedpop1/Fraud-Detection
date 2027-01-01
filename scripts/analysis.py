"""Analysis functions: query the database and compute results for the dashboard."""

import streamlit as st

import pandas as pd

from scripts.database import run_query
# Which "specification":(table + column) each filter uses
_FILTER_TABLE = {
    "year": ("incidents", "year"),
    "accident_area": ("incidents", "accident_area"),
    "vehicle_category": ("vehicles", "vehicle_category"),
}

# similar to the specification design pattern 
def build_filters(filters):
    """Turn active filters into extra JOINs, a WHERE clause, and params."""
    joins, conditions, params = [], [], []
    for key, value in (filters or {}).items():
        if value in (None, "All"):
            continue
        table, col = _FILTER_TABLE[key]
        alias = f"flt_{key}"
        joins.append(f"JOIN {table} {alias} ON c.claim_id = {alias}.claim_id")
        conditions.append(f"{alias}.{col} = ?")
        params.append(value)
    join_sql = (" " + " ".join(joins)) if joins else ""
    where_sql = (" WHERE " + " AND ".join(conditions)) if conditions else ""
    return join_sql, where_sql, params

def get_overview_stats(filters=None):
    """Return the headline KPIs as a dict."""
    join_sql, where_sql, fparams = build_filters(filters)
    stats = run_query(f"""
        SELECT COUNT(*) AS total, SUM(c.fraud_found) AS frauds
        FROM claims c{join_sql}
        {where_sql}
    """, params=fparams)
    total = int(stats["total"][0] or 0)
    frauds = int(stats["frauds"][0] or 0)
    fraud_rate = (frauds / total * 100) if total else 0
    n_makes = int(run_query("SELECT COUNT(*) AS n FROM makes")["n"][0])

    return {
        "total": total,
        "frauds": frauds,
        "fraud_rate": fraud_rate,
        "n_makes": n_makes,
    }
# Which table each category column lives in (also an allow-list for safety)
_CATEGORY_TABLE = {
    "fault": "incidents",
    "accident_area": "incidents",
    "vehicle_category": "vehicles",
    "base_policy": "policies",
    "sex": "customers",
    "marital_status": "customers",
    "past_number_of_claims": "claims",
    "age_of_policyholder": "customers",
}
@st.cache_data
def fraud_rate_by(column, filters=None):
    """Return claim count, fraud count and fraud rate (%) for each value of `column`."""
    table = _CATEGORY_TABLE[column]
    join_sql, where_sql, fparams = build_filters(filters)
    sql = f"""
        SELECT t.{column}                                     AS category,
               COUNT(*)                                       AS claims,
               SUM(c.fraud_found)                             AS frauds,
               ROUND(100.0 * SUM(c.fraud_found) / COUNT(*), 2) AS fraud_rate
        FROM claims c
        JOIN {table} t ON c.claim_id = t.claim_id{join_sql}
        {where_sql}
        GROUP BY t.{column}
        ORDER BY fraud_rate DESC
    """
    return run_query(sql, params=fparams)
@st.cache_data
def fraud_rate_by_make(min_claims=100, filters=None):
    """Fraud rate (%) per car make, keeping only makes with enough claims."""
    join_sql, where_sql, fparams = build_filters(filters)
    sql = f"""
        SELECT c.make_name                                    AS category,
               COUNT(*)                                       AS claims,
               SUM(c.fraud_found)                             AS frauds,
               ROUND(100.0 * SUM(c.fraud_found) / COUNT(*), 2) AS fraud_rate
        FROM make_claims c{join_sql}
        {where_sql}
        GROUP BY c.make_name
        HAVING COUNT(*) >= ?
        ORDER BY fraud_rate DESC
    """
    return run_query(sql, params=fparams + [min_claims])
@st.cache_data
def fraud_rate_pivot(row_col, col_col, filters=None):
    """Fraud rate (%) for each combination of two category columns (for a heatmap)."""
    row_table = _CATEGORY_TABLE[row_col]
    col_table = _CATEGORY_TABLE[col_col]
    join_sql, where_sql, fparams = build_filters(filters)
    sql = f"""
        SELECT r.{row_col}                                     AS row_cat,
               k.{col_col}                                     AS col_cat,
               ROUND(100.0 * SUM(c.fraud_found) / COUNT(*), 2) AS fraud_rate
        FROM claims c
        JOIN {row_table} r ON c.claim_id = r.claim_id
        JOIN {col_table} k ON c.claim_id = k.claim_id{join_sql}
        {where_sql}
        GROUP BY r.{row_col}, k.{col_col}
    """
    data = run_query(sql, params=fparams)
    return data.pivot(index="row_cat", columns="col_cat", values="fraud_rate")
@st.cache_data
def counts_by(column, filters=None):
    """Genuine and fraud claim counts for each value of `column`."""
    table = _CATEGORY_TABLE[column]
    join_sql, where_sql, fparams = build_filters(filters)
    sql = f"""
        SELECT t.{column}                                  AS category,
               SUM(CASE WHEN c.fraud_found = 0 THEN 1 ELSE 0 END) AS genuine,
               SUM(c.fraud_found)                          AS fraud
        FROM claims c
        JOIN {table} t ON c.claim_id = t.claim_id{join_sql}
        {where_sql}
        GROUP BY t.{column}
        ORDER BY (genuine + fraud) DESC
    """
    return run_query(sql, params=fparams)
@st.cache_data
def age_by_fraud(filters=None):
    """Policyholder ages with their fraud flag, for a histogram."""
    join_sql, where_sql, fparams = build_filters(filters)
    sql = f"""
        SELECT cu.age AS age, c.fraud_found AS fraud
        FROM claims c
        JOIN customers cu ON c.claim_id = cu.claim_id{join_sql}
        {where_sql}
    """
    return run_query(sql, params=fparams)
@st.cache_data
def fraud_vs_genuine(filters=None):
    """Overall counts of genuine vs fraud claims."""
    join_sql, where_sql, fparams = build_filters(filters)
    return run_query(f"""
        SELECT SUM(CASE WHEN c.fraud_found = 0 THEN 1 ELSE 0 END) AS genuine,
               SUM(c.fraud_found)                                 AS fraud
        FROM claims c{join_sql}
        {where_sql}
    """, params=fparams)
@st.cache_data
def fraud_rate_by_month(filters=None):
    """Fraud rate (%) per accident month, in calendar order."""
    join_sql, where_sql, fparams = build_filters(filters)
    sql = f"""
        SELECT i.month                                        AS month,
               ROUND(100.0 * SUM(c.fraud_found) / COUNT(*), 2) AS fraud_rate
        FROM claims c
        JOIN incidents i ON c.claim_id = i.claim_id{join_sql}
        {where_sql}
        GROUP BY i.month
    """
    data = run_query(sql, params=fparams)
    order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
             "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    data["month"] = pd.Categorical(data["month"], categories=order, ordered=True)
    return data.sort_values("month")
def get_filtered_years():
    return run_query("SELECT DISTINCT year FROM incidents ORDER BY year")["year"].tolist()
def get_accident_areas():
    return run_query("SELECT DISTINCT accident_area FROM incidents ORDER BY accident_area")["accident_area"].tolist()
def get_vehicle_category():
    return run_query("SELECT DISTINCT vehicle_category FROM vehicles ORDER BY vehicle_category")["vehicle_category"].tolist()