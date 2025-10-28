"""
Weather Data Collector for Soil Moisture Prediction
Collects weather data from OpenWeatherMap API
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
import json
import os
from dotenv import load_dotenv
import time

load_dotenv()

class WeatherDataCollector:
    """Collects and stores weather data from OpenWeatherMap API"""
    
    def __init__(self):
        self.api_key = os.getenv('OPENWEATHER_API_KEY')
        self.lat = float(os.getenv('LATITUDE', 7.835))
        self.lon = float(os.getenv('LONGITUDE', 125.128))
        self.base_url = "http://api.openweathermap.org/data/2.5"
        
        if not self.api_key:
            raise ValueError("OPENWEATHER_API_KEY not found in .env file")
        
    def fetch_current_weather(self):
        """Fetch current weather data"""
        url = f"{self.base_url}/weather"
        params = {
            'lat': self.lat,
            'lon': self.lon,
            'appid': self.api_key,
            'units': 'metric'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching weather data: {e}")
            return None
    
    def fetch_forecast(self):
        """Fetch 5-day forecast (3-hour intervals)"""
        url = f"{self.base_url}/forecast"
        params = {
            'lat': self.lat,
            'lon': self.lon,
            'appid': self.api_key,
            'units': 'metric'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching forecast: {e}")
            return None
    
    def parse_weather_data(self, weather_json):
        """Extract relevant features from weather JSON"""
        if not weather_json:
            return None
            
        data = {
            'timestamp': datetime.fromtimestamp(weather_json['dt']),
            'temperature': weather_json['main']['temp'],
            'feels_like': weather_json['main']['feels_like'],
            'temp_min': weather_json['main']['temp_min'],
            'temp_max': weather_json['main']['temp_max'],
            'pressure': weather_json['main']['pressure'],
            'humidity': weather_json['main']['humidity'],
            'wind_speed': weather_json['wind']['speed'],
            'wind_deg': weather_json['wind'].get('deg', 0),
            'cloudiness': weather_json['clouds']['all'],
            'rain_1h': weather_json.get('rain', {}).get('1h', 0),
            'rain_3h': weather_json.get('rain', {}).get('3h', 0),
            'weather_main': weather_json['weather'][0]['main'],
            'weather_description': weather_json['weather'][0]['description']
        }
        return data
    
    def parse_forecast_data(self, forecast_json):
        """Parse forecast data into list of weather observations"""
        if not forecast_json:
            return []
        
        forecast_list = []
        for item in forecast_json['list']:
            data = self.parse_weather_data(item)
            if data:
                forecast_list.append(data)
        return forecast_list
    
    def save_data(self, data, filename='weather_data.csv'):
        """Save data to CSV"""
        filepath = f'data/raw/{filename}'
        
        # Create directory if it doesn't exist
        os.makedirs('data/raw', exist_ok=True)
        
        df = pd.DataFrame([data])
        
        # Append to existing file or create new
        if os.path.exists(filepath):
            df.to_csv(filepath, mode='a', header=False, index=False)
            print(f"Data appended to {filepath}")
        else:
            df.to_csv(filepath, index=False)
            print(f"New file created: {filepath}")
    
    def collect_and_save_current(self):
        """Collect current weather and save"""
        weather = self.fetch_current_weather()
        if weather:
            data = self.parse_weather_data(weather)
            if data:
                self.save_data(data)
                return data
        return None
    
    def collect_and_save_forecast(self, filename='forecast_data.csv'):
        """Collect forecast and save"""
        forecast = self.fetch_forecast()
        if forecast:
            forecast_list = self.parse_forecast_data(forecast)
            if forecast_list:
                df = pd.DataFrame(forecast_list)
                filepath = f'data/raw/{filename}'
                os.makedirs('data/raw', exist_ok=True)
                df.to_csv(filepath, index=False)
                print(f"Forecast saved to {filepath}")
                return forecast_list
        return None


def main():
    """Main function to collect weather data"""
    print("Starting Weather Data Collection...")
    print("=" * 50)
    
    collector = WeatherDataCollector()
    
    # Collect current weather
    print("\n1. Collecting current weather data...")
    current = collector.collect_and_save_current()
    if current:
        print(f"   Temperature: {current['temperature']}°C")
        print(f"   Humidity: {current['humidity']}%")
        print(f"   Wind Speed: {current['wind_speed']} m/s")
    
    # Collect forecast
    print("\n2. Collecting forecast data...")
    forecast = collector.collect_and_save_forecast()
    if forecast:
        print(f"   Collected {len(forecast)} forecast points")
    
    print("\n" + "=" * 50)
    print("Data collection complete!")


if __name__ == "__main__":
    main()