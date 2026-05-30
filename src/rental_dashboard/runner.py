from typing import Dict, Optional

from rental_dashboard.api_clients import fetch_rentcast_listings
from rental_dashboard.database import init_db, save_snapshot
from rental_dashboard.llm import generate_market_brief
from rental_dashboard.scoring import compute_deal_scores, compute_market_metrics
from rental_dashboard.visualization import listings_to_dataframe


def run_market_analysis(
    zip_code: str = "92612",
    limit: int = 50,
    display_output: bool = True,
    rentcast_api_key: Optional[str] = None,
) -> Dict:
    init_db()

    raw_listings = fetch_rentcast_listings(
        zip_code,
        limit=limit,
        api_key=rentcast_api_key,
    )
    listings = compute_deal_scores(raw_listings)
    metrics = compute_market_metrics(listings)

    city = listings[0].get("city", zip_code) if listings else zip_code
    brief = generate_market_brief(metrics, zip_code, city)
    snapshot_ts = save_snapshot(zip_code, listings, brief, metrics)
    df = listings_to_dataframe(listings)

    if display_output:
        from rental_dashboard.notebook_display import display_analysis

        display_analysis(zip_code, metrics, brief, snapshot_ts, df)

    return {
        "zip_code": zip_code,
        "timestamp": snapshot_ts,
        "listings": listings,
        "metrics": metrics,
        "brief": brief,
        "df": df,
    }
