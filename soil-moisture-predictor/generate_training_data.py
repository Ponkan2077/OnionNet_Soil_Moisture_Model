"""
Generate Synthetic Training Data for Soil Moisture Model
Creates realistic soil moisture values based on weather data and physical models
For loamy soil conditions
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os


class SyntheticSoilMoistureGenerator:
    """Generates realistic soil moisture data for training"""
    
    # Loamy soil parameters
    FIELD_CAPACITY = 30.0  # % volumetric water content
    WILTING_POINT = 15.0   # % volumetric water content
    SATURATION = 45.0      # % volumetric water content
    
    def __init__(self, initial_moisture=25.0):
        """
        Initialize generator
        initial_moisture: Starting soil moisture (% volumetric)
        """
        self.current_moisture = initial_moisture
        self.field_capacity = self.FIELD_CAPACITY
        self.wilting_point = self.WILTING_POINT
        self.saturation = self.SATURATION
    
    def calculate_infiltration(self, rainfall, current_moisture):
        """
        Calculate how much rainfall infiltrates into soil
        Returns: infiltration amount (mm)
        """
        # Maximum infiltration capacity decreases as soil gets wetter
        moisture_fraction = current_moisture / self.saturation
        
        # Loamy soil has good infiltration when dry, lower when saturated
        max_infiltration_rate = 25 * (1 - moisture_fraction**2)  # mm/hour
        
        # Assume rainfall occurs over 1 hour period
        infiltration = min(rainfall, max_infiltration_rate)
        
        return infiltration
    
    def calculate_drainage(self, current_moisture):
        """
        Calculate drainage (deep percolation) from soil
        Occurs when soil moisture exceeds field capacity
        Returns: drainage amount (mm)
        """
        if current_moisture <= self.field_capacity:
            return 0.0
        
        # Drainage increases exponentially above field capacity
        excess = current_moisture - self.field_capacity
        # Loamy soil drains moderately fast
        drainage_coefficient = 0.3
        drainage = excess * drainage_coefficient
        
        return drainage
    
    def calculate_actual_et(self, et0, current_moisture):
        """
        Calculate actual evapotranspiration based on soil moisture
        ET is reduced when soil is dry
        Returns: actual ET (mm/day)
        """
        # Calculate stress factor
        available_water = self.field_capacity - self.wilting_point
        current_available = current_moisture - self.wilting_point
        
        if current_available <= 0:
            stress_factor = 0.1  # Minimal ET at wilting point
        elif current_available >= available_water:
            stress_factor = 1.0  # No stress at or above field capacity
        else:
            # Linear reduction in ET as soil dries
            stress_factor = 0.1 + 0.9 * (current_available / available_water)
        
        actual_et = et0 * stress_factor
        return actual_et
    
    def update_soil_moisture(self, rainfall, et0, time_step_hours=3):
        """
        Update soil moisture based on water balance
        rainfall: mm over time step
        et0: mm/day
        time_step_hours: hours between measurements (default 3 for forecast data)
        Returns: new soil moisture (%)
        """
        # Convert ET0 to time step
        et0_timestep = et0 * (time_step_hours / 24)
        
        # 1. Add rainfall (with infiltration limit)
        infiltration = self.calculate_infiltration(rainfall, self.current_moisture)
        
        # Convert mm to % volumetric (assume 30cm root zone)
        # 1mm = 0.1cm over 1m² → in 30cm depth = 0.1/30 = 0.00333 = 0.333%
        moisture_increase = infiltration * 0.333
        
        self.current_moisture += moisture_increase
        
        # 2. Subtract evapotranspiration
        actual_et = self.calculate_actual_et(et0_timestep, self.current_moisture)
        moisture_decrease = actual_et * 0.333
        
        self.current_moisture -= moisture_decrease
        
        # 3. Account for drainage
        drainage = self.calculate_drainage(self.current_moisture)
        drainage_decrease = drainage * 0.333
        self.current_moisture -= drainage_decrease
        
        # 4. Apply constraints
        self.current_moisture = max(self.wilting_point * 0.5, 
                                   min(self.saturation, self.current_moisture))
        
        # Add small random variation (±2%) to simulate measurement uncertainty
        noise = np.random.normal(0, 0.5)
        self.current_moisture += noise
        
        return self.current_moisture
    
    def generate_soil_moisture_series(self, weather_df):
        """
        Generate soil moisture time series based on weather data
        """
        soil_moisture = []
        
        for idx, row in weather_df.iterrows():
            # Get weather inputs
            rainfall = row.get('rainfall', 0)
            et0 = row.get('et0', 3.0)  # Default 3mm/day if not available
            
            # Update soil moisture
            new_moisture = self.update_soil_moisture(rainfall, et0, time_step_hours=3)
            soil_moisture.append(new_moisture)
        
        return soil_moisture


def generate_historical_weather(days=365, start_date='2023-01-01'):
    """
    Generate synthetic historical weather data
    Mimics Philippines tropical climate patterns
    """
    dates = pd.date_range(start=start_date, periods=days*8, freq='3H')  # 3-hour intervals
    
    data = []
    for date in dates:
        # Seasonal temperature pattern (Philippines climate)
        day_of_year = date.timetuple().tm_yday
        base_temp = 27 + 2 * np.sin(2 * np.pi * (day_of_year - 80) / 365)  # 25-29°C range
        
        # Daily temperature variation
        hour = date.hour
        hour_variation = 3 * np.sin((hour - 6) * np.pi / 12)  # ±3°C daily range
        
        temp = base_temp + hour_variation + np.random.normal(0, 1)
        
        # Humidity (typically high in Philippines)
        base_humidity = 75 + 10 * np.sin(2 * np.pi * day_of_year / 365)
        humidity = base_humidity + np.random.normal(0, 5)
        humidity = max(50, min(95, humidity))
        
        # Rainfall (wet season Jun-Nov, dry season Dec-May)
        if 150 <= day_of_year <= 330:  # Wet season
            rain_prob = 0.3
            rain_intensity = 8
        else:  # Dry season
            rain_prob = 0.1
            rain_intensity = 3
        
        if np.random.random() < rain_prob:
            rainfall = np.random.exponential(rain_intensity)
        else:
            rainfall = 0
        
        # Wind speed (typically moderate)
        wind = 2 + np.random.exponential(1.5)
        wind = min(wind, 10)
        
        # Cloudiness (related to rainfall)
        if rainfall > 0:
            cloudiness = 70 + np.random.normal(0, 15)
        else:
            cloudiness = 30 + np.random.normal(0, 20)
        cloudiness = max(0, min(100, cloudiness))
        
        data.append({
            'timestamp': date,
            'temperature': round(temp, 1),
            'temp_min': round(temp - 1, 1),
            'temp_max': round(temp + 1, 1),
            'feels_like': round(temp + 0.5, 1),
            'humidity': round(humidity, 1),
            'pressure': round(1013 + np.random.normal(0, 5), 1),
            'wind_speed': round(wind, 1),
            'wind_deg': np.random.randint(0, 360),
            'cloudiness': round(cloudiness, 1),
            'rain_1h': 0,
            'rain_3h': round(rainfall, 2),
            'weather_main': 'Rain' if rainfall > 0 else 'Clouds' if cloudiness > 50 else 'Clear',
            'weather_description': 'light rain' if rainfall > 0 else 'scattered clouds'
        })
    
    return pd.DataFrame(data)


def main():
    """Generate complete training dataset"""
    print("Generating synthetic training data for loamy soil...")
    print("=" * 60)
    
    # Create directories
    os.makedirs('data/training', exist_ok=True)
    
    # Step 1: Generate historical weather (1 year)
    print("\n1. Generating historical weather data (365 days)...")
    weather_df = generate_historical_weather(days=365)
    print(f"   Generated {len(weather_df)} weather records")
    
    # Step 2: Add engineered features
    print("\n2. Engineering features...")
    from feature_engineering import FeatureEngineer
    
    engineer = FeatureEngineer(latitude=7.835)
    weather_df = engineer.engineer_features(weather_df)
    print("   Features engineered successfully")
    
    # Step 3: Generate soil moisture values
    print("\n3. Generating soil moisture values...")
    generator = SyntheticSoilMoistureGenerator(initial_moisture=25.0)
    weather_df['soil_moisture'] = generator.generate_soil_moisture_series(weather_df)
    print(f"   Soil moisture range: {weather_df['soil_moisture'].min():.1f}% - "
          f"{weather_df['soil_moisture'].max():.1f}%")
    
    # Step 4: Save training dataset
    print("\n4. Saving training dataset...")
    output_path = 'data/training/soil_moisture_training_data.csv'
    weather_df.to_csv(output_path, index=False)
    print(f"   Saved to: {output_path}")
    
    # Step 5: Display statistics
    print("\n" + "=" * 60)
    print("Dataset Statistics:")
    print("=" * 60)
    print(f"Total records: {len(weather_df)}")
    print(f"Date range: {weather_df['timestamp'].min()} to {weather_df['timestamp'].max()}")
    print(f"\nSoil Moisture Statistics:")
    print(f"  Mean: {weather_df['soil_moisture'].mean():.2f}%")
    print(f"  Std: {weather_df['soil_moisture'].std():.2f}%")
    print(f"  Min: {weather_df['soil_moisture'].min():.2f}%")
    print(f"  Max: {weather_df['soil_moisture'].max():.2f}%")
    
    print(f"\nKey Features Available:")
    feature_cols = ['temperature', 'humidity', 'rainfall', 'et0', 
                   'rain_7day', 'et0_cumulative_7day', 'vpd', 'soil_water_deficit']
    for col in feature_cols:
        if col in weather_df.columns:
            print(f"  ✓ {col}")
    
    print("\n" + "=" * 60)
    print("Training data generation complete!")
    print("You can now run train_model.py to train the prediction model.")


if __name__ == "__main__":
    main()