import math
import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import WeatherRequestSerializer

ML_FLASK_URL = "http://10.30.21.194:5000/predict"

cities = {
    "New_York": {"lat": 40.7128, "lon": -74.006, "country": "USA"},
    "Moscow": {"lat": 55.7558, "lon": 37.6176, "country": "Russia"},
    "Cairo": {"lat": 30.0444, "lon": 31.2357, "country": "Egypt"},
    "Muscat": {"lat": 23.6143, "lon": 58.5453, "country": "Oman"},
    "Riyadh": {"lat": 24.7136, "lon": 46.6753, "country": "KSA"},
    "Paris": {"lat": 48.8566, "lon": 2.3522, "country": "France"},
    "Madrid": {"lat": 40.4168, "lon": -3.7038, "country": "Spain"},
}


def get_weather_recommendations(forecast):
    recommendations = []
    icon = "☀️"  # Default icon (sunny)

    def to_float(value):
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    temp = to_float(forecast.get('temperature_c'))
    humidity = to_float(forecast.get('humidity_percent'))
    precipitation = to_float(forecast.get('precipitation_mm'))
    wind_speed = to_float(forecast.get('wind_speed_ms'))
    pressure = to_float(forecast.get('pressure_hpa'))

    # Temperature-based icons
    if temp is not None:
        if temp > 35:
            recommendations.append("Heat alert: stay hydrated and avoid direct sun exposure.")
            icon = "🔥"
        elif temp < 0:
            recommendations.append("Cold alert: dress warmly and limit outdoor time.")
            icon = "❄️"
        elif 20 <= temp <= 30:
            icon = "⛅"

    # Precipitation overrides icon
    if precipitation is not None:
        if precipitation > 10:
            recommendations.append("Heavy rain expected: carry an umbrella and watch for flooding.")
            icon = "🌧️"
        elif precipitation > 0:
            recommendations.append("Light rain: consider carrying an umbrella.")
            icon = "🌦️"

    if humidity is not None:
        if humidity > 85:
            recommendations.append("High humidity: be cautious of heat stress.")
        elif humidity < 20:
            recommendations.append("Low humidity: consider moisturizing skin and stay hydrated.")

    if wind_speed is not None and wind_speed > 15:
        recommendations.append("Strong winds: secure loose objects outdoors.")
        icon = "💨"

    if pressure is not None and pressure < 1000:
        recommendations.append("Low pressure detected: weather may be unstable.")

    if not recommendations:
        recommendations.append("Weather looks good. Have a nice day!")

    return {
        "recommendations": recommendations,
        "icon": icon
    }


class WeatherPredictionView(APIView):
    def get(self, request):
        serializer = WeatherRequestSerializer(data=request.query_params)
        if serializer.is_valid():
            lat = serializer.validated_data['lat']
            lon = serializer.validated_data['lon']
            date = serializer.validated_data['date'].isoformat()

            city = None
            for name, info in cities.items():
                if math.isclose(info['lat'], lat, abs_tol=0.01) and math.isclose(info['lon'], lon, abs_tol=0.01):
                    city = name
                    break

            if city is None:
                return Response({"error": "City not found"}, status=status.HTTP_404_NOT_FOUND)

            try:
                ml_response = requests.post(
                    ML_FLASK_URL,
                    json={"city": city, "date": date},
                    timeout=10
                )
                ml_response.raise_for_status()
                prediction = ml_response.json()
            except Exception as e:
                return Response({"error": f"ML service error: {str(e)}"}, status=status.HTTP_502_BAD_GATEWAY)

            risk_assessment = {
                "temperature_risk": 0.3,
                "precipitation_risk": 0.2,
                "wind_risk": 0.1,
                "humidity_risk": 0.2,
                "overall": 0.25
            }
            recommendations_data = get_weather_recommendations(prediction)

            response_data = {
                "city": city,
                "latitude": lat,
                "longitude": lon,
                "forecast": {
                    "date": date,
                    "temperature_c": round(float(prediction.get('temperature_c', 0)), 2),
                    "humidity_percent": round(float(prediction.get('humidity_percent', 0)), 2),
                    "precipitation_mm": round(float(prediction.get('precipitation_mm', 0)), 2),
                    "wind_speed_ms": round(float(prediction.get('wind_speed_ms', 0)), 2),
                    "pressure_hpa": round(float(prediction.get('pressure_hpa', 0)), 2),
                    "description": "Generated in real time",
                    "icon": "",
                },
                "risk_assessment": risk_assessment,
                "recommendations": recommendations_data,
                "suitability_score": 1.0 - risk_assessment.get('overall', 0.0),
                "analyzed_at": date,
                "metadata": {
                    "source": "ML Prediction Service",
                    "location": {"latitude": lat, "longitude": lon},
                    "climatology_data_available": False,
                    "historical_data_points": 0
                }
            }

            icon = recommendations_data.get('icon', '⛅')

            response_data["forecast"]["icon"] = icon

            return Response(response_data, status=status.HTTP_200_OK)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
