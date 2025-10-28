"""
Feature Engineering for Soil Moisture Prediction
Calculates ET0, rainfall features, and soil water balance
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


class FeatureEngineer:
    """Feature engineering for soil moisture prediction"""
    
    def __init__(self, latitude=7.835):
        """
        Initialize feature engineer
        latitude: Location latitude for solar radiation calculations
        """
        self.latitude = latitude
        
    def calculate_et0_hargreaves(self, temp_min, temp_max, temp_mean, day_of_year):
        """
        Calculate reference evapotranspiration using Hargreaves equation
        Simple temperature-based method
        """
        # Extraterrestrial radiation (Ra) calculation
        lat_rad = np.radians(self.latitude)
        
        # Solar declination
        declination = 0.409 * np.sin(2 * np.pi * day_of_year / 365 - 1.39)
        
        # Sunset hour angle
        sunset_angle = np.arccos(-np.tan(lat_rad) * np.tan(declination))
        
        # Inverse relative distance Earth-Sun
        dr = 1 + 0.033 * np.cos(2 * np.pi * day_of_year / 365)
        
        # Extraterrestrial radiation (MJ/m²/day)
        Ra = (24 * 60 / np.pi) * 0.082 * dr * (
            sunset_angle * np.sin(lat_rad) * np.sin(declination) +
            np.cos(lat_rad) * np.cos(declination) * np.sin(sunset_angle)
        )
        
        # Hargreaves equation
        et0 = 0.0023 * (temp_mean + 17.8) * np.sqrt(temp_max - temp_min) * Ra
        
        return max(0, et0)  # ET0 cannot be negative
    
    def calculate_et0_penman_monteith(self, temp, humidity, wind_speed, 
                                     cloudiness, pressure, day_of_year):
        """
        Calculate ET0 using FAO Penman-Monteith equation
        More accurate but requires more inputs
        """
        # Constants
        psychrometric = 0.067  # kPa/°C
        
        # Saturation vapor pressure (es)
        es = 0.6108 * np.exp(17.27 * temp / (temp + 237.3))
        
        # Actual vapor pressure (ea)
        ea = es * humidity / 100
        
        # Slope of vapor pressure curve
        delta = 4098 * es / ((temp + 237.3) ** 2)
        
        # Net radiation estimation (simplified)
        # Solar radiation based on cloudiness
        Rs = (1 - cloudiness / 100) * 25  # MJ/m²/day (simplified)
        Rn = 0.77 * Rs - 3.5  # Net radiation (simplified)
        
        # Soil heat flux (negligible for daily calculations)
        G = 0
        
        # Wind speed at 2m height (assuming measurement at 10m)
        u2 = wind_speed * 4.87 / np.log(67.8 * 10 - 5.42)
        
        # Penman-Monteith equation
        numerator = 0.408 * delta * (Rn - G) + psychrometric * (900 / (temp + 273)) * u2 * (es - ea)
        denominator = delta + psychrometric * (1 + 0.34 * u2)
        
        et0 = numerator / denominator
        
        return max(0, et0)  # ET0 cannot be negative
    
    def calculate_vpd(self, temp, humidity):
        """
        Calculate Vapor Pressure Deficit (VPD)
        Indicates atmospheric demand for water
        """
        # Saturation vapor pressure
        es = 0.6108 * np.exp(17.27 * temp / (temp + 237.3))
        
        # Actual vapor pressure
        ea = es * humidity / 100
        
        # VPD
        vpd = es - ea
        
        return vpd
    
    def calculate_rainfall_features(self, df):
        """
        Calculate rolling rainfall statistics
        """
        # Ensure rain_3h column exists
        if 'rain_3h' not in df.columns:
            df['rain_3h'] = 0
        
        # Fill NaN values
        df['rain_3h'] = df['rain_3h'].fillna(0)
        
        # Rolling sums (convert 3h to different periods)
        df['rain_24h'] = df['rain_3h'].rolling(window=8, min_periods=1).sum()  # 24h = 8 * 3h
        df['rain_3day'] = df['rain_3h'].rolling(window=24, min_periods=1).sum()  # 3 days
        df['rain_7day'] = df['rain_3h'].rolling(window=56, min_periods=1).sum()  # 7 days
        
        # Days since last rain
        df['days_since_rain'] = 0
        days_counter = 0
        for i in range(len(df)):
            if df.loc[i, 'rain_3h'] > 0.1:  # Threshold 0.1mm
                days_counter = 0
            else:
                days_counter += 0.125  # 3 hours = 0.125 days
            df.loc[i, 'days_since_rain'] = days_counter
        
        # Rainfall intensity
        df['rain_intensity'] = df['rain_3h'] / 3  # mm/hour
        
        return df
    
    def calculate_soil_water_balance(self, df):
        """
        Calculate soil water deficit for loamy soil
        """
        # Loamy soil parameters
        field_capacity = 30.0  # % volumetric
        wilting_point = 15.0
        
        # Available water capacity
        awc = field_capacity - wilting_point
        
        # Ensure required columns exist
        if 'et0' not in df.columns:
            df['et0'] = 3.0  # Default value
        if 'rain_7day' not in df.columns:
            df['rain_7day'] = 0
        
        # Simple water balance
        # Deficit = ET - Rainfall (over 7 days)
        et_7day = df['et0'] * 7  # Assuming daily ET0
        water_input = df['rain_7day']
        
        df['soil_water_deficit'] = et_7day - water_input
        
        # Normalize by AWC
        df['water_stress_index'] = df['soil_water_deficit'] / (awc * 300)  # 300mm root zone
        
        return df
    
    def add_temporal_features(self, df):
        """
        Add time-based features
        """
        # Ensure timestamp is datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Day of year
        df['day_of_year'] = df['timestamp'].dt.dayofyear
        
        # Month
        df['month'] = df['timestamp'].dt.month
        
        # Hour
        df['hour'] = df['timestamp'].dt.hour
        
        # Seasonal encoding (sin/cos for cyclical nature)
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
        
        return df
    
    def engineer_features(self, df):
        """
        Main feature engineering pipeline
        """
        # Make a copy
        df = df.copy()
        
        # Add temporal features first
        df = self.add_temporal_features(df)
        
        # Calculate ET0 using both methods
        et0_hargreaves = []
        et0_penman = []
        
        for idx, row in df.iterrows():
            # Hargreaves
            et0_h = self.calculate_et0_hargreaves(
                row['temp_min'],
                row['temp_max'],
                row['temperature'],
                row['day_of_year']
            )
            et0_hargreaves.append(et0_h)
            
            # Penman-Monteith
            et0_pm = self.calculate_et0_penman_monteith(
                row['temperature'],
                row['humidity'],
                row['wind_speed'],
                row['cloudiness'],
                row['pressure'],
                row['day_of_year']
            )
            et0_penman.append(et0_pm)
        
        df['et0_hargreaves'] = et0_hargreaves
        df['et0_penman'] = et0_penman
        
        # Use average of both methods
        df['et0'] = (df['et0_hargreaves'] + df['et0_penman']) / 2
        
        # Calculate VPD
        df['vpd'] = df.apply(lambda row: self.calculate_vpd(row['temperature'], row['humidity']), axis=1)
        
        # Rainfall features
        df = self.calculate_rainfall_features(df)
        
        # Cumulative ET0
        df['et0_cumulative_7day'] = df['et0'].rolling(window=56, min_periods=1).sum()
        
        # Soil water balance
        df = self.calculate_soil_water_balance(df)
        
        # Additional derived features
        df['temp_humidity_interaction'] = df['temperature'] * (100 - df['humidity']) / 100
        df['et0_rain_ratio'] = df['et0'] / (df['rain_24h'] + 1)  # +1 to avoid division by zero
        
        return df


def main():
    """Test feature engineering"""
    print("Testing Feature Engineering Module...")
    
    # Create sample data
    dates = pd.date_range(start='2024-01-01', periods=100, freq='3H')
    sample_data = pd.DataFrame({
        'timestamp': dates,
        'temperature': np.random.uniform(25, 32, 100),
        'temp_min': np.random.uniform(23, 28, 100),
        'temp_max': np.random.uniform(28, 35, 100),
        'humidity': np.random.uniform(60, 90, 100),
        'wind_speed': np.random.uniform(1, 5, 100),
        'cloudiness': np.random.uniform(20, 80, 100),
        'pressure': np.random.uniform(1010, 1020, 100),
        'rain_3h': np.random.exponential(2, 100)
    })
    
    # Engineer features
    engineer = FeatureEngineer(latitude=7.835)
    engineered = engineer.engineer_features(sample_data)
    
    print(f"\nOriginal features: {len(sample_data.columns)}")
    print(f"Engineered features: {len(engineered.columns)}")
    print(f"\nNew features added:")
    new_features = set(engineered.columns) - set(sample_data.columns)
    for feature in sorted(new_features):
        print(f"  - {feature}")
    
    print("\nFeature Engineering Test Complete!")


if __name__ == "__main__":
    main()