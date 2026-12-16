# 🌤️ Full-Stack Weather App

A full-stack weather web app by [Shakil Khan](https://github.com/holleshakilkhan-bit) — built with **Python (Flask) + SQLite** on the backend, **HTML, CSS, JavaScript** on the frontend, and live data from the **Open-Meteo API** (free, no API key needed).

## ✨ Features

- 🔍 Search weather by any city name
- 🌡️ Current temperature, condition, humidity and wind speed
- 📅 7-day forecast with rain chance
- 🕘 Search history saved in SQLite database
- 🔌 REST API (JSON)
- 📱 Clean, responsive UI — defaults to Jessore, Bangladesh 🇧🇩

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Weather Data | Open-Meteo API |
| API | REST (JSON) |

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/weather?city=Jessore` | Current weather + 7-day forecast |
| GET | `/api/history` | Last 10 searches |

## 🚀 How to run

```bash
git clone https://github.com/holleshakilkhan-bit/weather-app.git
cd weather-app
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## 📁 Project Structure

```
weather-app/
├── app.py            # Flask backend + REST API + frontend
├── requirements.txt  # Flask, requests
├── .gitignore
└── README.md
```

---

<p align="center">Made with ❤️ by <a href="https://github.com/holleshakilkhan-bit">Shakil Khan</a> · Jessore, Bangladesh 🇧🇩</p>
