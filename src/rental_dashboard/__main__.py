import argparse

from rental_dashboard.runner import run_market_analysis


def main() -> None:
    parser = argparse.ArgumentParser(description="Run rental market analysis.")
    parser.add_argument("zip_code", nargs="?", default="92612")
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--no-display", action="store_true")
    args = parser.parse_args()

    result = run_market_analysis(
        zip_code=args.zip_code,
        limit=args.limit,
        display_output=not args.no_display,
    )
    metrics = result["metrics"]
    print(f"ZIP: {result['zip_code']}")
    print(f"Snapshot: {result['timestamp']}")
    print(f"Median rent: ${metrics['median_rent']:,.0f}")
    print(f"Listings: {metrics['listing_count']}")
    print(result["brief"])


if __name__ == "__main__":
    main()
