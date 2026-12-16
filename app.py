#!/usr/bin/env python3
"""
Full-Stack Weather App — by Shakil Khan
----------------------------------------
Backend : Python + Flask + SQLite (REST API + search history)
Frontend: HTML + CSS + JavaScript (served by Flask)
Data    : Open-Meteo API (free, no API key needed)

Run:  pip install -r requirements.txt && python app.py
Open: http://127.0.0.1:5000
"""
import sqlite3

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)
DB = "weather.db"

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Fog", 51: "Light drizzle", 53: "Drizzle", 55: "Drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow",
    80: "Rain showers", 81: "Rain showers", 82: "Heavy showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with hail",
}


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS searches (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   city TEXT NOT NULL,
                   temperature REAL,
                   condition TEXT,
                   searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
               )"""
        )


def fetch_weather(city):
    geo = requests.get(
        GEOCODING_URL, params={"name": city, "count": 1}, timeout=10
    ).json()
    results = geo.get("results")
    if not results:
        return None
    place = results[0]

    forecast = requests.get(
        FORECAST_URL,
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "timezone": "auto",
            "forecast_days": 7,
        },
        timeout=10,
    ).json()

    current = forecast["current"]
    daily = forecast["daily"]
    return {
        "city": place["name"],
        "country": place.get("country", ""),
        "temperature": current["temperature_2m"],
        "humidity": current["relative_humidity_2m"],
        "wind_speed": current["wind_speed_10m"],
        "condition": WEATHER_CODES.get(current["weather_code"], "Unknown"),
        "forecast": [
            {
                "date": daily["time"][i],
                "max": daily["temperature_2m_max"][i],
                "min": daily["temperature_2m_min"][i],
                "rain_chance": daily["precipitation_probability_max"][i],
            }
            for i in range(len(daily["time"]))
        ],
    }


# ---------------- REST API ----------------

@app.route("/api/weather", methods=["GET"])
def weather():
    city = (request.args.get("city") or "Jessore").strip()
    try:
        data = fetch_weather(city)
    except requests.RequestException:
        return jsonify({"error": "Weather service unavailable"}), 502
    if data is None:
        return jsonify({"error": f"City not found: {city}"}), 404
    with get_db() as conn:
        conn.execute(
            "INSERT INTO searches (city, temperature, condition) VALUES (?, ?, ?)",
            (data["city"], data["temperature"], data["condition"]),
        )
    return jsonify(data)


@app.route("/api/history", methods=["GET"])
def history():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM searches ORDER BY id DESC LIMIT 10"
        ).fetchall()
    return jsonify([dict(row) for row in rows])


# ---------------- Frontend ----------------

@app.route("/")
def index():
    return INDEX_HTML


INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Weather App — Shakil Khan</title>
<style>
  * { box-sizing:border-box; font-family:'Segoe UI', Arial, sans-serif; }
  body { margin:0; min-height:100vh; background:linear-gradient(135deg,#0f172a,#0369a1);
         padding:40px 16px; display:flex; justify-content:center; }
  .card { width:100%; max-width:560px; background:#fff; border-radius:20px;
          padding:28px; box-shadow:0 20px 50px rgba(0,0,0,.35); height:fit-content; }
  h1 { margin:0 0 4px; color:#0f172a; }
  .sub { color:#64748b; margin:0 0 20px; font-size:14px; }
  .row { display:flex; gap:8px; }
  input { flex:1; padding:12px; border:2px solid #e2e8f0; border-radius:10px; font-size:15px; }
  input:focus { outline:none; border-color:#0284c7; }
  button { background:#0284c7; color:#fff; border:none; padding:12px 20px;
           border-radius:10px; font-size:15px; cursor:pointer; }
  .temp { font-size:64px; font-weight:bold; color:#0f172a; margin:16px 0 0; }
  .cond { color:#475569; font-size:18px; margin:0 0 12px; }
  .meta { display:flex; gap:16px; color:#334155; margin-bottom:20px; flex-wrap:wrap; }
  .days { display:grid; grid-template-columns:repeat(auto-fit,minmax(70px,1fr)); gap:8px; }
  .day { background:#f1f5f9; border-radius:12px; padding:10px; text-align:center; font-size:13px; }
  .day b { display:block; color:#0f172a; }
  .error { color:#dc2626; }
</style>
</head>
<body>
<div class="card">
  <h1>🌤️ Weather App</h1>
  <p class="sub">Full-stack app by Shakil Khan — Flask + Open-Meteo API</p>
  <div class="row">
    <input id="city" value="Jessore" placeholder="City name likho..."
           onkeydown="if(event.key==='Enter')search()">
    <button onclick="search()">Search</button>
  </div>
  <div id="result"></div>
</div>
<script>
async function search() {
  const city = document.getElementById('city').value.trim() || 'Jessore';
  const box = document.getElementById('result');
  box.innerHTML = '<p>Loading...</p>';
  const res = await fetch('/api/weather?city=' + encodeURIComponent(city));
  const d = await res.json();
  if (d.error) { box.innerHTML = `<p class="error">${d.error}</p>`; return; }
  box.innerHTML = `
    <p class="temp">${d.temperature}°C</p>
    <p class="cond">${d.condition} — ${d.city}, ${d.country}</p>
    <div class="meta"><span>💧 Humidity: ${d.humidity}%</span>
    <span>💨 Wind: ${d.wind_speed} km/h</span></div>
    <div class="days">${d.forecast.map(f => `
      <div class="day"><b>${f.date.slice(5)}</b>${f.max}° / ${f.min}°
      <br>🌧️ ${f.rain_chance ?? 0}%</div>`).join('')}</div>`;
}
search();
</script>
</body>
</html>"""


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
