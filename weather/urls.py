from django.urls import path
from . import views

urlpatterns = [
    path('weather/', views.WeatherPredictionView.as_view(), name='weather-prediction'),
]
