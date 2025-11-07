import requests
from datetime import datetime
from typing import Dict, List, Union

def get_current_weather(city: str, api_key: str) -> Dict[str, Union[str, float]]:
    """
    Récupère les données météo actuelles pour une ville donnée
    Args:
        city: Nom de la ville
        api_key: Clé API OpenWeatherMap
    Returns:
        Dictionnaire avec les données météo actuelles
    """
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        'q': city,
        'appid': api_key,
        'units': 'metric',
        'lang': 'fr'
    }
    
    response = requests.get(base_url, params=params)
    response.raise_for_status()
    data = response.json()
    
    # Traduction des directions du vent
    wind_directions = [
        "Nord", "Nord-Nord-Est", "Nord-Est", "Est-Nord-Est",
        "Est", "Est-Sud-Est", "Sud-Est", "Sud-Sud-Est",
        "Sud", "Sud-Sud-Ouest", "Sud-Ouest", "Ouest-Sud-Ouest",
        "Ouest", "Ouest-Nord-Ouest", "Nord-Ouest", "Nord-Nord-Ouest"
    ]
    
    wind_deg = data['wind'].get('deg', 0)
    wind_dir_index = round(wind_deg / 22.5) % 16
    wind_direction = wind_directions[wind_dir_index]
    
    # Calcul de l'indice UV (nécessite un autre appel API)
    uv_index = get_uv_index(data['coord']['lat'], data['coord']['lon'], api_key)
    
    return {
        'city': data['name'],
        'country': data['sys']['country'],
        'temperature': round(data['main']['temp'], 1),
        'feels_like': round(data['main']['feels_like'], 1),
        'humidity': data['main']['humidity'],
        'wind_speed': round(data['wind']['speed'] * 3.6, 1),  # Conversion en km/h
        'wind_direction': wind_direction,
        'wind_degrees': wind_deg,
        'uv_index': uv_index,
        'weather_description': data['weather'][0]['description'],
        'weather_icon': data['weather'][0]['icon'],
        'pressure': data['main']['pressure'],
        'visibility': data.get('visibility', 'N/A'),
        'clouds': data['clouds']['all'],
        'sunrise': datetime.fromtimestamp(data['sys']['sunrise']).strftime('%H:%M'),
        'sunset': datetime.fromtimestamp(data['sys']['sunset']).strftime('%H:%M'),
        'timestamp': datetime.fromtimestamp(data['dt']).strftime('%Y-%m-%d %H:%M:%S'),
        'coordinates': {
            'lat': data['coord']['lat'],
            'lon': data['coord']['lon']
        }
    }

def get_hourly_forecast(city: str, api_key: str, hours: int = 24) -> Dict[str, Union[str, List]]:
    """
    Récupère les prévisions horaires pour une ville donnée
    Args:
        city: Nom de la ville
        api_key: Clé API OpenWeatherMap
        hours: Nombre d'heures de prévision (max 48)
    Returns:
        Dictionnaire avec les prévisions horaires
    """
    hours = min(max(hours, 1), 48)  # Limite entre 1 et 48 heures
    
    base_url = "http://api.openweathermap.org/data/2.5/forecast"
    params = {
        'q': city,
        'appid': api_key,
        'units': 'metric',
        'lang': 'fr',
        'cnt': hours
    }
    
    response = requests.get(base_url, params=params)
    response.raise_for_status()
    data = response.json()
    
    hourly_forecast = []
    for item in data['list']:
        hourly_forecast.append({
            'datetime': datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d %H:%M:%S'),
            'timestamp': item['dt'],
            'temperature': round(item['main']['temp'], 1),
            'feels_like': round(item['main']['feels_like'], 1),
            'humidity': item['main']['humidity'],
            'wind_speed': round(item['wind']['speed'] * 3.6, 1),
            'wind_direction': item['wind'].get('deg', 'N/A'),
            'weather_description': item['weather'][0]['description'],
            'weather_icon': item['weather'][0]['icon'],
            'precipitation_probability': round(item.get('pop', 0) * 100, 0),
            'clouds': item['clouds']['all'],
            'pressure': item['main']['pressure']
        })
    
    return {
        'city': data['city']['name'],
        'country': data['city']['country'],
        'hourly_forecast': hourly_forecast,
        'forecast_count': len(hourly_forecast)
    }

def get_daily_forecast(city: str, api_key: str, days: int = 7) -> Dict[str, Union[str, List]]:
    """
    Récupère les prévisions journalières pour une ville donnée
    Args:
        city: Nom de la ville
        api_key: Clé API OpenWeatherMap
        days: Nombre de jours de prévision (max 16)
    Returns:
        Dictionnaire avec les prévisions journalières
    """
    days = min(max(days, 1), 16)  # Limite entre 1 et 16 jours
    
    base_url = "http://api.openweathermap.org/data/2.5/forecast/daily"
    params = {
        'q': city,
        'appid': api_key,
        'units': 'metric',
        'lang': 'fr',
        'cnt': days
    }
    
    response = requests.get(base_url, params=params)
    response.raise_for_status()
    data = response.json()
    
    daily_forecast = []
    for day in data['list']:
        daily_forecast.append({
            'date': datetime.fromtimestamp(day['dt']).strftime('%Y-%m-%d'),
            'timestamp': day['dt'],
            'temperature': {
                'day': round(day['temp']['day'], 1),
                'night': round(day['temp']['night'], 1),
                'min': round(day['temp']['min'], 1),
                'max': round(day['temp']['max'], 1)
            },
            'humidity': day['humidity'],
            'wind_speed': round(day['speed'] * 3.6, 1),
            'wind_direction': day.get('deg', 'N/A'),
            'weather_description': day['weather'][0]['description'],
            'weather_icon': day['weather'][0]['icon'],
            'precipitation': day.get('rain', 0),
            'clouds': day['clouds'],
            'uvi': day.get('uvi', 'N/A')  # Indice UV
        })
    
    return {
        'city': data['city']['name'],
        'country': data['city']['country'],
        'daily_forecast': daily_forecast,
        'forecast_count': len(daily_forecast)
    }

def get_uv_index(lat: float, lon: float, api_key: str) -> float:
    """
    Récupère l'indice UV pour des coordonnées données
    Args:
        lat: Latitude
        lon: Longitude
        api_key: Clé API OpenWeatherMap
    Returns:
        Indice UV
    """
    base_url = "http://api.openweathermap.org/data/2.5/uvi"
    params = {
        'lat': lat,
        'lon': lon,
        'appid': api_key
    }
    
    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()
        return round(data['value'], 1)
    except:
        return 'N/A'