"""Chart functions for the dashboard. All charts share one style for a consistent look."""

import matplotlib
matplotlib.use("Agg")         
import matplotlib.pyplot as plt
import seaborn as sns

# --- One palette used everywhere  ---
ACCENT = "#185fa5"     # default bars
FRAUD = "#c0392b"      # fraud
GENUINE = "#5dade2"    # genuine
BASELINE = "#8a8a8a"   # the average reference line
TEXT = "#2c2c2c"
def set_style():
    """Apply one consistent look to every chart."""
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({
        "figure.figsize": (6, 3.6),
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "grid.color": "#e8e8e8",
        "font.size": 10,
    })
set_style() 

def bar_fraud_rate(data, title, baseline=None):
    """Bar chart of fraud rate (%) per category, with an optional baseline line."""
    fig, ax = plt.subplots()
    bars = ax.bar(data["category"].astype(str), data["fraud_rate"], color=ACCENT)

    # value label on top of each bar
    for b, v in zip(bars, data["fraud_rate"]):
        ax.text(b.get_x() + b.get_width() / 2, v, f"{v:.1f}%",
                ha="center", va="bottom", fontsize=9, color=TEXT)
    # rotate x labels when there are many/long categories, so they don't overlap
    if len(data) > 4:
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    # baseline = overall fraud rate, so each bar is read against the average
    if baseline is not None:
        ax.axhline(baseline, color=BASELINE, linestyle="--", linewidth=1)
        ax.text(ax.get_xlim()[1], baseline, f" avg {baseline:.1f}%",
                va="center", ha="left", fontsize=8, color=BASELINE)

    ax.set_title(title)
    ax.set_ylabel("Fraud rate (%)")
    ax.set_xlabel("")
    ax.margins(y=0.18)       # headroom so labels aren't clipped
    sns.despine(ax=ax)       # remove top/right spines → clean frame
    fig.tight_layout()
    return fig

def barh_fraud_rate(data, title, baseline=None):
    """Horizontal bar chart of fraud rate (%) per category."""
    d = data.sort_values("fraud_rate")          # ascending → highest ends up on top
    fig, ax = plt.subplots(figsize=(6, 4.5))
    bars = ax.barh(d["category"].astype(str), d["fraud_rate"], color=ACCENT)

    for b, v in zip(bars, d["fraud_rate"]):
        ax.text(v, b.get_y() + b.get_height() / 2, f" {v:.1f}%",
                va="center", fontsize=8, color=TEXT)

    if baseline is not None:
        ax.axvline(baseline, color=BASELINE, linestyle="--", linewidth=1)   # vertical now

    ax.set_title(title)
    ax.set_xlabel("Fraud rate (%)")
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig