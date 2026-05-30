import statistics
from collections import defaultdict
from typing import Dict, List


def compute_deal_scores(listings: List[Dict]) -> List[Dict]:
    bed_groups = defaultdict(list)

    for listing in listings:
        sqft = listing.get("squareFootage") or 0
        rent = listing.get("price") or 0
        beds = listing.get("bedrooms", 1)

        if sqft > 0 and rent > 0:
            bed_groups[beds].append(rent / sqft)

    medians = {beds: statistics.median(values) for beds, values in bed_groups.items() if values}
    scored = []

    for listing in listings:
        sqft = listing.get("squareFootage") or 0
        rent = listing.get("price") or 0
        beds = listing.get("bedrooms", 1)

        if sqft > 0 and rent > 0 and beds in medians:
            price_sqft = rent / sqft
            pct = (price_sqft - medians[beds]) / medians[beds]

            if pct < -0.10:
                score = "Underpriced"
            elif pct > 0.10:
                score = "Overpriced"
            else:
                score = "Fair"
        else:
            price_sqft = 0
            pct = 0
            score = "Unknown"

        listing["price_sqft"] = round(price_sqft, 2)
        listing["deal_pct"] = round(pct * 100, 1)
        listing["deal_score"] = score
        scored.append(listing)

    return scored


def compute_market_metrics(listings: List[Dict]) -> Dict:
    rents = [listing["price"] for listing in listings if listing.get("price")]
    price_sqfts = [listing["price_sqft"] for listing in listings if listing.get("price_sqft")]
    one_bed = [
        listing["price"]
        for listing in listings
        if listing.get("bedrooms") == 1 and listing.get("price")
    ]
    two_bed = [
        listing["price"]
        for listing in listings
        if listing.get("bedrooms") == 2 and listing.get("price")
    ]

    return {
        "median_rent": round(statistics.median(rents), 0) if rents else 0,
        "avg_rent": round(statistics.mean(rents), 0) if rents else 0,
        "avg_sqft": round(statistics.mean(price_sqfts), 2) if price_sqfts else 0,
        "listing_count": len(listings),
        "median_1br": round(statistics.median(one_bed), 0) if one_bed else 0,
        "median_2br": round(statistics.median(two_bed), 0) if two_bed else 0,
        "underpriced": sum(1 for listing in listings if listing.get("deal_score") == "Underpriced"),
        "overpriced": sum(1 for listing in listings if listing.get("deal_score") == "Overpriced"),
    }
