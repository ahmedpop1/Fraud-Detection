"""Analysis functions: query the database and compute results for the dashboard."""

from scripts.database import run_query


def get_overview_stats():
    """Return the headline KPIs as a dict."""
    stats = run_query("SELECT COUNT(*) AS total, SUM(fraud_found) AS frauds FROM claims")
    total = int(stats["total"][0])
    frauds = int(stats["frauds"][0])
    fraud_rate = frauds / total * 100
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
def fraud_rate_by(column):
    """Return claim count, fraud count and fraud rate (%) for each value of `column`."""
    table = _CATEGORY_TABLE[column]   
    sql = f"""
        SELECT t.{column}                                     AS category,
               COUNT(*)                                       AS claims,
               SUM(c.fraud_found)                             AS frauds,
               ROUND(100.0 * SUM(c.fraud_found) / COUNT(*), 2) AS fraud_rate
        FROM claims c
        JOIN {table} t ON c.claim_id = t.claim_id
        GROUP BY t.{column}
        ORDER BY fraud_rate DESC
    """
    return run_query(sql)
def fraud_rate_by_make(min_claims=100):
    """Fraud rate (%) per car make, keeping only makes with enough claims."""
    sql = """
        SELECT m.make_name                                    AS category,
               COUNT(*)                                       AS claims,
               SUM(c.fraud_found)                             AS frauds,
               ROUND(100.0 * SUM(c.fraud_found) / COUNT(*), 2) AS fraud_rate
        FROM claims c
        JOIN vehicles v ON c.claim_id = v.claim_id
        JOIN makes m    ON v.make_id = m.make_id
        GROUP BY m.make_name
        HAVING COUNT(*) >= ?
        ORDER BY fraud_rate DESC
    """
    return run_query(sql, params=[min_claims])