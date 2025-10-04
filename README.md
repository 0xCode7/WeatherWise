# Weather Prediction API

This Django-based Weather Prediction API serves real-time weather forecasts by receiving geographic coordinates, mapping them to cities, and relaying the request to an external ML model served by a Flask backend. It can also integrate NASA POWER API data for climatology and historical weather data.

---

## Features

* Accepts latitude, longitude, and date as input.
* Maps coordinates to predefined city names.
* Sends city and date to an external ML Flask service for weather forecast predictions.
* Returns structured forecast data including temperature, humidity, precipitation, wind speed, and pressure.
* Provides risk assessment and actionable recommendations based on weather conditions.
* Uses NASA POWER API for external weather data and climatology if required.

---

## API Endpoint

`GET /api/weather/predict/`

### Query Parameters

| Parameter | Type  | Required | Description                              |
| --------- | ----- | -------- | ---------------------------------------- |
| `lat`     | float | Yes      | Latitude of the location                 |
| `lon`     | float | Yes      | Longitude of the location                |
| `date`    | date  | Yes      | Date for forecast in `YYYY-MM-DD` format |

---

### Example Request

```http
GET /api/weather/predict/?lat=30.0444&lon=31.2357&date=2025-10-04
```

---

### Example Response

```json
{
  "city": "Cairo",
  "latitude": 30.0444,
  "longitude": 31.2357,
  "forecast": {
    "temperature_c": 22.14,
    "humidity_percent": 55.25,
    "precipitation_mm": 1.17,
    "wind_speed_ms": 3.2,
    "pressure_hpa": 1013.1,
    "description": "Generated in real time",
    "icon": "⛅"
  },
  "risk_assessment": {
    "temperature_risk": 0.3,
    "precipitation_risk": 0.2,
    "wind_risk": 0.1,
    "humidity_risk": 0.2,
    "overall": 0.25
  },
  "recommendations": [
    "Stay hydrated and avoid direct sun exposure.",
    "Carry an umbrella due to light precipitation.",
    "Secure loose objects outdoors as wind speeds may increase."
  ],
  "suitability_score": 0.75,
  "analyzed_at": "2025-10-04",
  "metadata": {
    "source": "ML Prediction Service",
    "location": {
      "latitude": 30.0444,
      "longitude": 31.2357
    },
    "climatology_data_available": false,
    "historical_data_points": 0
  }
}
```

---

## Installation

1. Clone the repository and navigate into the directory:

   ```bash
   git clone <repository-url>
   cd <project-directory>
   ```

2. Set up a Python virtual environment and activate it:

   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
   ```

3. Install the requirements:

   ```bash
   pip install -r requirements.txt
   ```

4. Update Django settings and `views.py` with the correct ML Flask URL.

5. Run Django migrations if applicable:

   ```bash
   python manage.py migrate
   ```

6. Start the Django development server:

   ```bash
   python manage.py runserver
   ```

7. Query the endpoint with `lat`, `lon`, and `date` as shown above.

---

## Extending

* Add dynamic reverse geocoding for city detection.
* Enhance risk assessment and recommendations logic.
* Implement caching and authentication.

---

## License

MIT License
