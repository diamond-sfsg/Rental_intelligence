from typing import Dict

import pandas as pd
from IPython.display import Markdown, display

from rental_dashboard.visualization import (
    estimate_mortgage_payment,
    plot_deal_score_distribution,
    plot_median_rent_by_bedroom,
    plot_rent_distribution,
    plot_snapshot_trend,
)


def display_market_summary(metrics: Dict, brief: str, snapshot_ts: str) -> None:
    display(Markdown("## AI Market Brief"))
    display(Markdown(brief))
    display(Markdown(f"**Generated:** {snapshot_ts[:16].replace('T', ' ')} UTC"))

    summary = pd.DataFrame(
        [
            {
                "Median Rent": metrics["median_rent"],
                "Average Rent": metrics["avg_rent"],
                "1BR Median": metrics["median_1br"],
                "2BR Median": metrics["median_2br"],
                "Average $/Sqft": metrics["avg_sqft"],
                "Active Listings": metrics["listing_count"],
                "Underpriced": metrics["underpriced"],
                "Overpriced": metrics["overpriced"],
            }
        ]
    )

    display(Markdown("## Market Summary"))
    display(summary)


def display_deal_alerts(df: pd.DataFrame, max_rows: int = 5) -> None:
    underpriced = df[df["deal_score"] == "Underpriced"].copy()
    display(Markdown("## Deal Alerts"))

    if underpriced.empty:
        display(Markdown("No underpriced listings found in this snapshot."))
        return

    display(underpriced.head(max_rows))


def display_analysis(zip_code: str, metrics: Dict, brief: str, snapshot_ts: str, df: pd.DataFrame) -> None:
    display_market_summary(metrics, brief, snapshot_ts)
    display_deal_alerts(df)

    display(Markdown("## Listing Table"))
    display(df.sort_values(["deal_score", "deal_pct"]).reset_index(drop=True))

    plot_rent_distribution(df)
    plot_median_rent_by_bedroom(df)
    plot_deal_score_distribution(df)
    plot_snapshot_trend(zip_code)

    mortgage = estimate_mortgage_payment()
    display(Markdown("## Buy vs. Rent Affordability Estimate"))
    display(
        pd.DataFrame(
            [
                {
                    "Home Price": mortgage["home_price"],
                    "Down Payment %": mortgage["down_payment_pct"],
                    "Loan Amount": mortgage["loan_amount"],
                    "30-Year Rate": mortgage["annual_rate"],
                    "Estimated Monthly Mortgage": round(mortgage["monthly_payment"], 0),
                    "Median Rent": metrics["median_rent"],
                    "Difference": round(abs(mortgage["monthly_payment"] - metrics["median_rent"]), 0),
                }
            ]
        )
    )
