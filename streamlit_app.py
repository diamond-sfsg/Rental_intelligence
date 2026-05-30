import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rental_dashboard.runner import run_market_analysis
from rental_dashboard.visualization import estimate_mortgage_payment


st.set_page_config(
    page_title="Rental Market Dashboard",
    layout="wide",
)

st.title("Rental Market Dashboard")

api_key = st.text_input("API Key", type="password")
zip_code = st.text_input("Zip Code", value="92612", max_chars=5)

if st.button("Search", type="primary"):
    clean_zip = zip_code.strip()

    if not clean_zip:
        st.error("Please enter a zip code.")
        st.stop()

    with st.spinner("Running market analysis..."):
        result = run_market_analysis(
            zip_code=clean_zip,
            display_output=False,
            rentcast_api_key=api_key.strip(),
        )

    metrics = result["metrics"]
    df = result["df"]

    st.subheader("AI Market Brief")
    st.write(result["brief"])
    st.caption(f"Generated: {result['timestamp'][:16].replace('T', ' ')} UTC")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Median Rent", f"${metrics['median_rent']:,.0f}")
    col2.metric("Average Rent", f"${metrics['avg_rent']:,.0f}")
    col3.metric("Active Listings", f"{metrics['listing_count']:,}")
    col4.metric("Avg $/Sqft", f"${metrics['avg_sqft']:.2f}")

    col5, col6, col7, col8 = st.columns(4)
    col5.metric("1BR Median", f"${metrics['median_1br']:,.0f}")
    col6.metric("2BR Median", f"${metrics['median_2br']:,.0f}")
    col7.metric("Underpriced", metrics["underpriced"])
    col8.metric("Overpriced", metrics["overpriced"])

    if not df.empty:
        left, right = st.columns(2)

        with left:
            fig = px.histogram(
                df[df["price"] > 0],
                x="price",
                nbins=20,
                title="Rent Distribution",
                labels={"price": "Monthly Rent ($)"},
            )
            st.plotly_chart(fig, use_container_width=True)

        with right:
            deal_counts = df["deal_score"].value_counts().reset_index()
            deal_counts.columns = ["score", "count"]
            fig = px.pie(
                deal_counts,
                names="score",
                values="count",
                title="Deal Score Distribution",
            )
            st.plotly_chart(fig, use_container_width=True)

        bed_med = df[df["price"] > 0].groupby("bedrooms")["price"].median().reset_index()
        bed_med["label"] = bed_med["bedrooms"].apply(
            lambda x: "Studio" if x == 0 else f"{int(x)}BR"
        )
        fig = px.bar(
            bed_med,
            x="label",
            y="price",
            title="Median Rent by Bedroom",
            labels={"price": "Median Rent ($)", "label": "Bedroom Type"},
        )
        st.plotly_chart(fig, use_container_width=True)

        underpriced = df[df["deal_score"] == "Underpriced"].copy()
        st.subheader("Deal Alerts")
        if underpriced.empty:
            st.info("No underpriced listings found in this snapshot.")
        else:
            st.dataframe(underpriced.head(5), use_container_width=True)

        st.subheader("Listing Table")
        st.dataframe(
            df.sort_values(["deal_score", "deal_pct"]).reset_index(drop=True),
            use_container_width=True,
        )

    mortgage = estimate_mortgage_payment()
    mortgage_df = pd.DataFrame(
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
    st.subheader("Buy vs. Rent Affordability Estimate")
    st.dataframe(mortgage_df, use_container_width=True)
