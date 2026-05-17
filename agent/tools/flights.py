import os
import requests


def search_flights(from_city: str, to_city: str, date: str, passengers: int = 1) -> dict:
    """
    Search for flights. Uses Amadeus API if credentials are set,
    otherwise returns mock data for development.
    """
    api_key = os.getenv("AMADEUS_API_KEY")
    api_secret = os.getenv("AMADEUS_API_SECRET")

    if api_key and api_secret:
        return _search_amadeus(api_key, api_secret, from_city, to_city, date, passengers)

    # Mock data for development
    return _mock_flights(from_city, to_city, date, passengers)


def _search_amadeus(api_key, api_secret, from_city, to_city, date, passengers):
    """Real Amadeus API call."""
    try:
        # Step 1: Get access token
        token_res = requests.post(
            "https://test.api.amadeus.com/v1/security/oauth2/token",
            data={
                "grant_type": "client_credentials",
                "client_id": api_key,
                "client_secret": api_secret,
            }
        )
        token = token_res.json().get("access_token")

        # Step 2: Search flights
        search_res = requests.get(
            "https://test.api.amadeus.com/v2/shopping/flight-offers",
            headers={"Authorization": f"Bearer {token}"},
            params={
                "originLocationCode": from_city,
                "destinationLocationCode": to_city,
                "departureDate": date,
                "adults": passengers,
                "max": 3,
            }
        )
        data = search_res.json()

        offers = []
        for offer in data.get("data", [])[:3]:
            itinerary = offer["itineraries"][0]
            segment = itinerary["segments"][0]
            offers.append({
                "airline": segment["carrierCode"],
                "flight_number": segment["number"],
                "departure": segment["departure"]["at"],
                "arrival": segment["arrival"]["at"],
                "duration": itinerary["duration"],
                "price": offer["price"]["total"],
                "currency": offer["price"]["currency"],
            })

        return {"status": "success", "flights": offers}

    except Exception as e:
        return {"status": "error", "message": str(e)}


def _mock_flights(from_city, to_city, date, passengers):
    """Mock flight data for development."""
    return {
        "status": "success",
        "flights": [
            {
                "airline": "Air India",
                "flight_number": "AI-101",
                "departure": f"{date} 08:30",
                "arrival": f"{date} 14:45",
                "duration": "9h 15m",
                "price": f"{520 * passengers}",
                "currency": "USD",
            },
            {
                "airline": "Emirates",
                "flight_number": "EK-524",
                "departure": f"{date} 11:00",
                "arrival": f"{date} 18:20",
                "duration": "10h 20m",
                "price": f"{610 * passengers}",
                "currency": "USD",
            },
            {
                "airline": "British Airways",
                "flight_number": "BA-118",
                "departure": f"{date} 22:15",
                "arrival": f"{date} 06:30+1",
                "duration": "9h 45m",
                "price": f"{580 * passengers}",
                "currency": "USD",
            },
        ]
    }
