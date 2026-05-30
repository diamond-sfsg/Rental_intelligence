from typing import Dict

from rental_dashboard.config import OPENAI_API_KEY


def _template_brief(metrics: Dict, zip_code: str, city: str) -> str:
    direction = "up" if metrics["underpriced"] < 3 else "competitive"
    return (
        f"The {city} ZIP {zip_code} rental market currently has "
        f"{metrics['listing_count']} active listings. Median rent is "
        f"${metrics['median_rent']:,.0f}/month, with 1BR units at "
        f"${metrics['median_1br']:,.0f} and 2BR units at "
        f"${metrics['median_2br']:,.0f}. Average rent per square foot is "
        f"${metrics['avg_sqft']:.2f}. The market appears {direction}, with "
        f"{metrics['underpriced']} listings flagged as underpriced and "
        f"{metrics['overpriced']} flagged as overpriced."
    )


def generate_market_brief(metrics: Dict, zip_code: str, city: str) -> str:
    if not OPENAI_API_KEY:
        return _template_brief(metrics, zip_code, city)

    prompt = f"""
You are a real estate market analyst. Write a 3-5 sentence market brief
for {city} ZIP {zip_code}. Use the numbers provided. Do not use bullets.

Data:
- Median rent: ${metrics['median_rent']:,.0f}/mo
- Median 1BR rent: ${metrics['median_1br']:,.0f}/mo
- Median 2BR rent: ${metrics['median_2br']:,.0f}/mo
- Average $/sqft: ${metrics['avg_sqft']:.2f}
- Active listings: {metrics['listing_count']}
- Underpriced listings: {metrics['underpriced']}
- Overpriced listings: {metrics['overpriced']}
"""

    try:
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.4,
        )
        return resp.choices[0].message.content.strip()
    except ImportError:
        try:
            import openai

            openai.api_key = OPENAI_API_KEY
            resp = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
                temperature=0.4,
            )
            return resp.choices[0].message.content.strip()
        except Exception as exc:
            print(f"OpenAI error: {exc}. Using template brief.")
            return _template_brief(metrics, zip_code, city)
    except Exception as exc:
        print(f"OpenAI error: {exc}. Using template brief.")
        return _template_brief(metrics, zip_code, city)


def _template_deal_explanation(score: str, pct: float, beds: int, dom: int) -> str:
    bed_str = "Studio" if beds == 0 else f"{beds}BR"

    if score == "Underpriced":
        return (
            f"This {bed_str} unit is priced {pct:.1f}% below the local median "
            f"$/sqft for comparable units. It has been listed for {dom} days, "
            "so it may be a strong value if the property condition and location are acceptable."
        )

    if score == "Overpriced":
        return (
            f"This {bed_str} unit is priced {pct:.1f}% above the local median "
            "$/sqft for comparable units. Renters may want to negotiate or compare it "
            "against similar listings nearby."
        )

    return (
        f"This {bed_str} unit is priced within 10% of the local median $/sqft. "
        "It appears fairly priced based on the current comparable rental set."
    )


def generate_deal_explanation(listing: Dict, zip_code: str) -> str:
    score = listing.get("deal_score", "Fair")
    pct = abs(listing.get("deal_pct", 0))
    beds = listing.get("bedrooms", 1)
    baths = listing.get("bathrooms", 1)
    sqft = listing.get("squareFootage", 0)
    rent = listing.get("price", 0)
    dom = listing.get("daysOnMarket", 0)
    price_sqft = listing.get("price_sqft", 0)

    if not OPENAI_API_KEY:
        return _template_deal_explanation(score, pct, beds, dom)

    direction = "below" if score == "Underpriced" else "above"
    prompt = f"""
You are a rental market analyst. Explain in 2-3 sentences why this listing
appears to be {score}.

Listing:
- ZIP: {zip_code}
- Beds/Baths: {beds}BR/{baths}BA
- Size: {sqft} sqft
- Rent: ${rent:,.0f}/mo
- $/sqft: ${price_sqft:.2f}
- Relative pricing: {pct:.1f}% {direction} local median $/sqft
- Days on market: {dom}
"""

    try:
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=120,
            temperature=0.3,
        )
        return resp.choices[0].message.content.strip()
    except ImportError:
        try:
            import openai

            openai.api_key = OPENAI_API_KEY
            resp = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=120,
                temperature=0.3,
            )
            return resp.choices[0].message.content.strip()
        except Exception as exc:
            print(f"OpenAI error: {exc}. Using template explanation.")
            return _template_deal_explanation(score, pct, beds, dom)
    except Exception as exc:
        print(f"OpenAI error: {exc}. Using template explanation.")
        return _template_deal_explanation(score, pct, beds, dom)
