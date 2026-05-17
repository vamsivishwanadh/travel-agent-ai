"""
Basic tests for tool functions using mock data.
Run with: python -m pytest tests/ -v
"""
from agent.tools.flights import search_flights
from agent.tools.hotels import search_hotels
from agent.tools.weather import get_weather


def test_flight_search_mock():
    result = search_flights("HYD", "LHR", "2025-06-10", 1)
    assert result["status"] == "success"
    assert len(result["flights"]) > 0
    assert "airline" in result["flights"][0]
    assert "price" in result["flights"][0]
    print("✅ Flight search mock works")


def test_hotel_search_mock():
    result = search_hotels("London", "2025-06-10", "2025-06-17", 150)
    assert result["status"] == "success"
    assert len(result["hotels"]) > 0
    assert "name" in result["hotels"][0]
    assert result["hotels"][0]["price_per_night"] <= 150
    print("✅ Hotel search mock works")


def test_weather_mock():
    result = get_weather("London", "June")
    assert result["status"] == "success"
    assert "temperature_c" in result
    assert "packing_tips" in result
    print("✅ Weather mock works")


def test_hotel_budget_filter():
    result = search_hotels("Paris", "2025-07-01", "2025-07-05", 100)
    for hotel in result["hotels"]:
        assert hotel["price_per_night"] <= 100
    print("✅ Hotel budget filter works")


if __name__ == "__main__":
    test_flight_search_mock()
    test_hotel_search_mock()
    test_weather_mock()
    test_hotel_budget_filter()
    print("\n✅ All tests passed")
