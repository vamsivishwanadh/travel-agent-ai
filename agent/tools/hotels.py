def search_hotels(city: str, checkin: str, checkout: str, budget: float = 200) -> dict:
    """
    Search for hotels. Returns mock data for development.
    Swap _mock_hotels for a real API call (Booking.com, Hotels.com) when ready.
    """
    try:
        budget = float(budget)
    except (TypeError, ValueError):
        budget = 200.0

    return _mock_hotels(city, checkin, checkout, budget)


def _mock_hotels(city, checkin, checkout, budget):
    """Mock hotel data for development."""
    options = [
        {
            "name": f"The Grand {city} Hotel",
            "rating": 4.5,
            "price_per_night": round(budget * 0.9, 2),
            "amenities": ["Free WiFi", "Breakfast included", "Pool"],
            "location": f"City Centre, {city}",
        },
        {
            "name": f"{city} Boutique Inn",
            "rating": 4.2,
            "price_per_night": round(budget * 0.7, 2),
            "amenities": ["Free WiFi", "Bar", "Gym"],
            "location": f"Old Town, {city}",
        },
        {
            "name": f"Budget Stay {city}",
            "rating": 3.8,
            "price_per_night": round(budget * 0.5, 2),
            "amenities": ["Free WiFi", "24hr Reception"],
            "location": f"Near Airport, {city}",
        },
    ]

    # Filter by budget
    affordable = [h for h in options if h["price_per_night"] <= budget]

    return {
        "status": "success",
        "city": city,
        "checkin": checkin,
        "checkout": checkout,
        "hotels": affordable or options[:1],
    }
