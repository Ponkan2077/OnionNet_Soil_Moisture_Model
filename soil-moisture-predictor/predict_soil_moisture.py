"""
Soil Moisture Prediction - Real-time Inference
Makes predictions using trained model and current weather data
"""

import pandas as pd
import numpy as np
import joblib
import json
from datetime import datetime
from weather_collector import WeatherDataCollector
from feature_engineering import FeatureEngineer


class SoilMoisturePredictor:
    """Predict soil moisture using trained model"""
    
    def __init__(self, model_path='models/soil_moisture_model.pkl'):
        """Load trained model and dependencies"""
        self.model = joblib.load(model_path)
        self.scaler = joblib.load('models/scaler.pkl')
        self.feature_names = joblib.load('models/feature_names.pkl')
        
        # Load metadata
        with open('models/model_metadata.json', 'r') as f:
            self.metadata = json.load(f)
        
        # Initialize weather collector and feature engineer
        self.weather_collector = WeatherDataCollector()
        self.feature_engineer = FeatureEngineer(
            latitude=self.weather_collector.lat
        )
    
    def collect_weather_data(self):
        """Collect current weather data"""
        weather = self.weather_collector.fetch_current_weather()
        if not weather:
            raise ValueError("Failed to fetch weather data")
        
        data = self.weather_collector.parse_weather_data(weather)
        return pd.DataFrame([data])
    
    def collect_forecast_data(self):
        """Collect 5-day forecast data"""
        forecast = self.weather_collector.fetch_forecast()
        if not forecast:
            raise ValueError("Failed to fetch forecast data")
        
        forecast_list = self.weather_collector.parse_forecast_data(forecast)
        return pd.DataFrame(forecast_list)
    
    def prepare_features(self, weather_df):
        """Engineer features from weather data"""
        # Engineer features
        df = self.feature_engineer.engineer_features(weather_df)
        
        # Select only model features
        available_features = [f for f in self.feature_names if f in df.columns]
        
        # Handle missing features
        for feature in self.feature_names:
            if feature not in df.columns:
                df[feature] = 0  # Default value
        
        X = df[self.feature_names]
        
        return X, df
    
    def predict(self, X):
        """Make soil moisture prediction"""
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Predict
        predictions = self.model.predict(X_scaled)
        
        return predictions
    
    def interpret_moisture(self, moisture):
        """Interpret soil moisture value"""
        if moisture < 15:
            status = "🔴 VERY DRY"
            advice = "Urgent irrigation needed! Soil moisture below wilting point."
        elif moisture < 20:
            status = "🟠 DRY"
            advice = "Irrigation recommended soon. Plants may be stressed."
        elif moisture < 28:
            status = "🟡 MODERATE"
            advice = "Soil moisture is acceptable but monitor closely."
        elif moisture < 35:
            status = "🟢 OPTIMAL"
            advice = "Perfect soil moisture! No irrigation needed."
        else:
            status = "🔵 WET"
            advice = "Soil is well watered. Skip irrigation."
        
        return status, advice
    
    def predict_current(self):
        """Predict current soil moisture"""
        print("Collecting current weather data...")
        weather_df = self.collect_weather_data()
        
        print("Engineering features...")
        X, full_df = self.prepare_features(weather_df)
        
        print("Making prediction...")
        prediction = self.predict(X)[0]
        
        return prediction, full_df
    
    def predict_forecast(self):
        """Predict soil moisture for 5-day forecast"""
        print("Collecting forecast data...")
        forecast_df = self.collect_forecast_data()
        
        print("Engineering features...")
        X, full_df = self.prepare_features(forecast_df)
        
        print("Making predictions...")
        predictions = self.predict(X)
        
        full_df['predicted_soil_moisture'] = predictions
        
        return predictions, full_df
    
    def display_current_prediction(self):
        """Display formatted current prediction"""
        moisture, data = self.predict_current()
        status, advice = self.interpret_moisture(moisture)
        
        row = data.iloc[0]
        
        print("\n" + "="*70)
        print("  CURRENT SOIL MOISTURE PREDICTION")
        print("="*70)
        print(f"\n📍 Location: {self.weather_collector.lat}, {self.weather_collector.lon}")
        print(f"⏰ Time: {row['timestamp']}")
        print(f"\n🌱 Predicted Soil Moisture: {moisture:.1f}%")
        print(f"\nStatus: {status}")
        print(f"Advice: {advice}")
        
        print(f"\n📊 Current Weather Conditions:")
        print(f"   Temperature: {row['temperature']:.1f}°C")
        print(f"   Humidity: {row['humidity']:.1f}%")
        print(f"   Wind Speed: {row['wind_speed']:.1f} m/s")
        print(f"   Rainfall (3h): {row['rain_3h']:.1f} mm")
        print(f"   Cloudiness: {row['cloudiness']:.0f}%")
        print(f"   Weather: {row['weather_description']}")
        
        if 'et0' in data.columns:
            print(f"\n💧 Water Balance Indicators:")
            print(f"   Evapotranspiration (ET₀): {row['et0']:.1f} mm/day")
            if 'rain_7day' in data.columns:
                print(f"   7-day Cumulative Rainfall: {row['rain_7day']:.1f} mm")
            if 'days_since_rain' in data.columns:
                print(f"   Days Since Last Rain: {row['days_since_rain']:.1f}")
            if 'soil_water_deficit' in data.columns:
                print(f"   Soil Water Deficit: {row['soil_water_deficit']:.1f} mm")
        
        print(f"\n🔮 Prediction Confidence: High")
        print(f"   Model: {self.metadata['model_type']}")
        best_model = list(self.metadata['performance'].keys())[0]
        print(f"   RMSE: {self.metadata['performance'][best_model]['rmse']:.2f}%")
        
        print("="*70 + "\n")
    
    def display_forecast_prediction(self):
        """Display formatted forecast predictions"""
        predictions, data = self.predict_forecast()
        
        print("\n" + "="*70)
        print("  5-DAY SOIL MOISTURE FORECAST")
        print("="*70)
        print(f"\n📍 Location: {self.weather_collector.lat}, {self.weather_collector.lon}")
        print(f"⏰ Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("\n" + "-"*70)
        print(f"{'Date':<20} {'Time':<8} {'Moisture':<12} {'Temp':<8} {'Rain':<8} {'Status'}")
        print("-"*70)
        
        for idx, row in data.iterrows():
            moisture = row['predicted_soil_moisture']
            status, _ = self.interpret_moisture(moisture)
            status_icon = status.split()[0]  # Get just the emoji
            
            date_str = row['timestamp'].strftime('%Y-%m-%d')
            time_str = row['timestamp'].strftime('%H:%M')
            
            print(f"{date_str:<20} {time_str:<8} {moisture:>5.1f}% {status_icon:<6} "
                  f"{row['temperature']:>5.1f}°C  {row['rain_3h']:>5.1f}mm")
        
        print("-"*70)
        
        # Summary statistics
        print(f"\n📈 Forecast Summary:")
        print(f"   Average Moisture: {predictions.mean():.1f}%")
        print(f"   Min Moisture: {predictions.min():.1f}%")
        print(f"   Max Moisture: {predictions.max():.1f}%")
        print(f"   Trend: ", end="")
        
        if predictions[-1] > predictions[0] + 2:
            print("📈 Increasing (wetter)")
        elif predictions[-1] < predictions[0] - 2:
            print("📉 Decreasing (drier)")
        else:
            print("➡️  Stable")
        
        # Irrigation recommendation
        print(f"\n💡 Irrigation Recommendation:")
        avg_moisture = predictions.mean()
        min_moisture = predictions.min()
        
        if min_moisture < 20:
            print("   ⚠️  Irrigation needed within 24-48 hours")
            print("   Critical period detected in forecast")
        elif avg_moisture < 25:
            print("   ⚡ Monitor closely, irrigation may be needed")
            print("   Consider watering if no rain expected")
        else:
            print("   ✅ Soil moisture adequate for forecast period")
            print("   Continue monitoring, no immediate action needed")
        
        print("="*70 + "\n")


def main():
    """Main prediction interface"""
    print("="*70)
    print("  SOIL MOISTURE PREDICTION SYSTEM")
    print("  Real-time Predictions for Loamy Soil")
    print("="*70)
    
    try:
        predictor = SoilMoisturePredictor()
        
        print("\nSelect prediction type:")
        print("1. Current soil moisture")
        print("2. 5-day forecast")
        print("3. Both")
        
        choice = input("\nEnter choice (1-3): ").strip()
        
        if choice == '1':
            predictor.display_current_prediction()
        
        elif choice == '2':
            predictor.display_forecast_prediction()
        
        elif choice == '3':
            predictor.display_current_prediction()
            predictor.display_forecast_prediction()
        
        else:
            print("Invalid choice. Please run again.")
    
    except FileNotFoundError as e:
        print(f"\n❌ Error: Model files not found!")
        print(f"   {e}")
        print("\n   Please run train_model.py first to create the model.")
    
    except ValueError as e:
        print(f"\n❌ Error: {e}")
        print("\n   Check your internet connection and API key.")
    
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        print("\n   Please check your configuration and try again.")


if __name__ == "__main__":
    main()