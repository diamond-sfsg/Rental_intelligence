from typing import Dict, List, Optional

import pandas as pd

from rental_dashboard.api_clients import fetch_mortgage_rate
from rental_dashboard.database import load_prior_snapshot


def listings_to_dataframe(listings: List[Dict]) -> pd.DataFrame:
    df = pd.DataFrame(listings)
    keep_cols = [
        "formattedAddress",
        "city",
        "zipCode",
        "bedrooms",
        "bathrooms",
        "squareFootage",
        "price",
        "price_sqft",
        "deal_score",
        "deal_pct",
        "daysOnMarket",
    ]
    existing_cols = [col for col in keep_cols if col in df.columns]
    return df[existing_cols].copy()


def plot_rent_distribution(df: pd.DataFrame):
    import plotly.express as px

    fig = px.histogram(
        df[df["price"] > 0],
        x="price",
        nbins=20,
        title="Rent Distribution",
        labels={"price": "Monthly Rent ($)"},
    )
    fig.show()


def plot_median_rent_by_bedroom(df: pd.DataFrame):
    import plotly.express as px

    bed_med = df[df["price"] > 0].groupby("bedrooms")["price"].median().reset_index()
    bed_med["label"] = bed_med["bedrooms"].apply(lambda x: "Studio" if x == 0 else f"{int(x)}BR")

    fig = px.bar(
        bed_med,
        x="label",
        y="price",
        title="Median Rent by Bedroom",
        labels={"price": "Median Rent ($)", "label": "Bedroom Type"},
    )
    fig.show()


def plot_deal_score_distribution(df: pd.DataFrame):
    import plotly.express as px

    deal_counts = df["deal_score"].value_counts().reset_index()
    deal_counts.columns = ["score", "count"]

    fig = px.pie(
        deal_counts,
        names="score",
        values="count",
        title="Deal Score Distribution",
    )
    fig.show()


def plot_snapshot_trend(zip_code: str):
    import plotly.express as px

    prior = load_prior_snapshot(zip_code)

    if prior is None or len(prior) <= 1:
        print("Not enough prior snapshots to plot a trend yet.")
        return

    prior["snapshot_ts"] = pd.to_datetime(prior["snapshot_ts"])
    fig = px.line(
        prior,
        x="snapshot_ts",
        y="median_rent",
        title="Median Rent Over Time",
        labels={
            "snapshot_ts": "Snapshot Time",
            "median_rent": "Median Rent ($)",
        },
    )
    fig.show()


def estimate_mortgage_payment(
    home_price: float = 650000,
    down_payment_pct: float = 20,
    annual_rate: Optional[float] = None,
    years: int = 30,
) -> Dict:
    if annual_rate is None:
        annual_rate = fetch_mortgage_rate()

    loan = home_price * (1 - down_payment_pct / 100)
    monthly_rate = annual_rate / 100 / 12
    n_payments = years * 12

    if monthly_rate > 0:
        payment = loan * monthly_rate / (1 - (1 + monthly_rate) ** -n_payments)
    else:
        payment = loan / n_payments

    return {
        "home_price": home_price,
        "down_payment_pct": down_payment_pct,
        "loan_amount": loan,
        "annual_rate": annual_rate,
        "monthly_payment": payment,
    }
