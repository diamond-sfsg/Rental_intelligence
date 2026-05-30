import datetime
import random
from typing import Dict, List


def mock_listings(zip_code: str) -> List[Dict]:
    random.seed(int(zip_code[-3:]) if zip_code.isdigit() else 42)

    cities = {
        "92612": ("Irvine", "CA"),
        "92618": ("Irvine", "CA"),
        "78701": ("Austin", "TX"),
        "10001": ("New York", "NY"),
    }
    city, state = cities.get(zip_code, ("Demo City", "CA"))

    base_rents = {
        "92612": 2800,
        "92618": 2650,
        "78701": 1900,
        "10001": 3800,
    }
    base = base_rents.get(zip_code, 2200)
    streets = [
        "Oak Ave",
        "Maple Dr",
        "University Blvd",
        "Main St",
        "Harbor Rd",
        "Barranca Pkwy",
        "Culver Dr",
        "Alton Pkwy",
        "Jamboree Rd",
    ]

    listings = []
    for i in range(24):
        beds = random.choice([0, 1, 1, 1, 2, 2, 2, 3])
        baths = 1.0 if beds <= 1 else 1.5 if beds == 2 else 2.0
        sqft = random.randint(450, 600) if beds == 0 else random.randint(600, 500 + beds * 450)
        rent = max(round(base + beds * 400 + random.gauss(0, 200), -1), 800)

        listings.append(
            {
                "id": f"mock-{zip_code}-{i:03d}",
                "formattedAddress": (
                    f"{random.randint(100, 9999)} {random.choice(streets)}, "
                    f"{city}, {state} {zip_code}"
                ),
                "city": city,
                "state": state,
                "zipCode": zip_code,
                "bedrooms": beds,
                "bathrooms": baths,
                "squareFootage": sqft,
                "price": rent,
                "daysOnMarket": random.randint(1, 45),
                "listedDate": (
                    datetime.date.today() - datetime.timedelta(days=random.randint(1, 45))
                ).isoformat(),
            }
        )

    return listings
