"""Tests for weather helpers. Run: python -m pytest test_app.py"""
import app as weather

def test_weather_codes():
    assert weather.WEATHER_CODES[0] == "Clear sky"
    assert weather.WEATHER_CODES[61] == "Light rain"

def test_home_page_loads():
    weather.init_db()
    assert weather.app.test_client().get("/").status_code == 200
