# Soil Moisture Prediction System for Loamy Soil

A machine learning system that predicts soil moisture using OpenWeatherMap API data, temperature, humidity, and calculated evapotranspiration specifically calibrated for loamy soil.

## 🌟 Features

- Real-time soil moisture prediction using weather data
- 5-day soil moisture forecast
- Evapotranspiration calculation (Penman-Monteith & Hargreaves methods)
- Optimized for loamy soil characteristics
- Multiple ML models (Random Forest, XGBoost, Gradient Boosting)
- Automated data collection and feature engineering
- Visual analytics and model performance tracking

## 📋 Requirements

- Python 3.8+
- OpenWeatherMap API key (free tier works)
- Internet connection for API access

## 🚀 Quick Start Guide

### Step 1: Installation

```bash
# Clone or download the project
cd soil-moisture-predictor

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configuration

Create a `.env` file in the project root:

```env
OPENWEATHER_API_KEY=your_api_key_here
LATITUDE=7.835
LONGITUDE=125.128
SOIL_TYPE=loamy
```

**Get your free API key:**
1. Visit https://openweathermap.org/api
2. Sign up for a free account
3. Navigate to API Keys section
4. Copy your API key

### Step 3: Generate Training Data

```bash
python generate_training_data.py
```

This creates synthetic training data (1 year) based on:
- Philippine tropical climate patterns
- Loamy soil water retention properties
- Physical water balance models

**Output:** `data/training/soil_moisture_training_data.csv`

### Step 4: Train the Model

```bash
python train_model.py
```

This will:
- Train 4 different models (Random Forest, XGBoost, Gradient Boosting, Ridge)
- Compare performance using time-series cross-validation
- Select the best model
- Save trained model and scaler
- Generate performance plots

**Expected Performance:**
- RMSE: 2-4% volumetric water content
- R²: 0.85-0.95

**Output Files:**
- `models/soil_moisture_model.pkl`
- `models/scaler.pkl`
- `models/feature_names.pkl`
- `models/model_metadata.json`
- `models/prediction_plot.png`
- `models/feature_importance.png`

### Step 5: Make Predictions

```bash
python predict_soil_moisture.py
```

**Options:**
1. Current soil moisture prediction
2. 5-day forecast
3. Both

**Example Output:**
```
📍 Location: 7.835, 125.128
⏰ Time: 2025-10-28 14:30:00

🌱 Predicted Soil Moisture: 24.3%

Status: 🟡 MODERATE - Monitor closely
Advice: Soil moisture is acceptable but trending dry.

📊 Current Weather Conditions:
   Temperature: 28.5°C
   Humidity: 75.2%
   Wind Speed: 2.3 m/s
```

## 📁 Project Structure

```
soil-moisture-predictor/
├── data/
│   ├── raw/              # Raw weather data
│   ├── processed/        # Engineered features
│   └── training/         # Training datasets
├── models/               # Trained models and plots
├── scripts/              # Utility scripts
├── weather_collector.py  # OpenWeatherMap API interface
├── feature_engineering.py # Feature calculation
├── generate_training_data.py # Synthetic data generation
├── train_model.py        # Model training
├── predict_soil_moisture.py # Prediction interface
├── requirements.txt
├── .env
└── README.md
```

## 🔬 How It Works

### 1. Weather Data Collection
- Fetches data from OpenWeatherMap API
- Parameters: temperature, humidity, wind, rainfall, cloudiness

### 2. Feature Engineering
Calculates derived features:

**Evapotranspiration (ET₀)**
- Hargreaves method (temperature-based)
- Penman-Monteith method (comprehensive)
- Accounts for: temperature, humidity, wind, solar radiation

**Rainfall Features**
- 24-hour cumulative rainfall
- 3-day and 7-day rainfall totals
- Days since last rain event
- Rainfall intensity patterns

**Soil Water Balance**
- Water deficit calculation
- Available water capacity (specific to loamy soil)
- Drainage estimation
- Infiltration capacity

**Temporal Features**
- Day of year (seasonal patterns)
- Cyclic encoding (sin/cos transforms)
- Month and hour indicators

### 3. Loamy Soil Properties

The model is calibrated for loamy soil with these characteristics:

| Property | Value | Description |
|----------|-------|-------------|
| Field Capacity | 30% | Optimal moisture after drainage |
| Wilting Point | 15% | Minimum moisture for plants |
| Saturation | 45% | Maximum water holding capacity |
| Available Water | 15% | Plant-available water range |
| Hydraulic Conductivity | 2.5 cm/hr | Moderate drainage rate |

### 4. Model Training

**Data Requirements:**
- Minimum: 500 observations
- Recommended: 2000+ observations (generated synthetically)
- Time-based split (80% train, 20% test)

**Models Evaluated:**
1. **Random Forest** - Ensemble of decision trees
2. **XGBoost** - Gradient boosted trees
3. **Gradient Boosting** - Sequential ensemble learning
4. **Ridge Regression** - Linear baseline

**Validation:**
- Time-series cross-validation (5 folds)
- Metrics: RMSE, MAE, R²
- Residual analysis

### 5. Prediction Pipeline

```
Weather Data → Feature Engineering → Scaling → Model → Soil Moisture %
     ↓              ↓                  ↓          ↓           ↓
  API Call    Calculate ET0      Normalize   Predict    Interpret
             Rain History        Features    (15-45%)   (Dry/Optimal/Wet)
             Soil Balance
```

## 📊 Understanding Predictions

### Soil Moisture Interpretation

| Range | Status | Action | Indicator |
|-------|--------|--------|-----------|
| < 15% | Very Dry | 🔴 Urgent irrigation needed | Below wilting point |
| 15-20% | Dry | 🟠 Irrigation recommended | Plants stressed |
| 20-28% | Moderate | 🟡 Monitor closely | Acceptable |
| 28-35% | Optimal | 🟢 No action needed | Ideal range |
| > 35% | Wet | 🔵 Well watered | Above field capacity |

### Key Factors Affecting Predictions

1. **Recent Rainfall** - Most influential factor
2. **Temperature** - Affects evapotranspiration rate
3. **Humidity** - Lower humidity = more water loss
4. **Wind Speed** - Higher wind = faster drying
5. **Season** - Dry vs wet season patterns

## 🔄 Continuous Data Collection

To improve model accuracy with real data:

### Option A: Automated Weather Logging

Create a cron job/scheduled task:

```bash
# Linux/Mac: Add to crontab
# Run every 3 hours
0 */3 * * * cd /path/to/project && python weather_collector.py

# Windows: Use Task Scheduler
# Action: Start a program
# Program: python
# Arguments: weather_collector.py
# Start in: C:\path\to\project
```

### Option B: Real Soil Moisture Sensors

If you have access to actual sensors:

1. Collect sensor readings with timestamps
2. Match with weather data
3. Replace synthetic data in `data/training/`
4. Retrain model with real data

**Sensor types for loamy soil:**
- Capacitive sensors (recommended)
- Tensiometers (for tension measurements)
- TDR sensors (high accuracy, expensive)

## 🛠️ Advanced Usage

### Custom Location

Modify `.env` file:
```env
LATITUDE=your_latitude
LONGITUDE=your_longitude
```

### Retrain with More Data

```bash
# Generate 2 years of data
python generate_training_data.py --days 730

# Retrain
python train_model.py
```

### Export Predictions to CSV

```python
from predict_soil_moisture import SoilMoisturePredictor

predictor = SoilMoisturePredictor()
predictions, df = predictor.predict_forecast()

# Save to CSV
df[['timestamp', 'predicted_soil_moisture', 'temperature', 
    'humidity', 'rainfall']].to_csv('forecast_output.csv', index=False)
```

### Integrate with Irrigation System

```python
from predict_soil_moisture import SoilMoisturePredictor

def check_irrigation_needed():
    predictor = SoilMoisturePredictor()
    moisture, data = predictor.predict_current()
    
    # Trigger irrigation if below 20%
    if moisture < 20:
        print("🚰 Starting irrigation system...")
        # Add your irrigation control code here
        return True
    return False
```

## 📈 Model Performance

### Expected Metrics (Synthetic Data)

- **RMSE**: 2-4% (typical for soil moisture models)
- **MAE**: 1.5-3%
- **R²**: 0.85-0.95

### Important Features (by importance)

1. 7-day cumulative rainfall (~25%)
2. Evapotranspiration (ET₀) (~18%)
3. Days since rain (~12%)
4. Temperature (~10%)
5. Humidity (~8%)
6. Soil water deficit (~7%)
7. Others (~20%)

## 🐛 Troubleshooting

### "API key not found" error
- Check `.env` file exists in project root
- Verify `OPENWEATHER_API_KEY=` has your actual key
- No quotes needed around the key

### "Training data not found" error
- Run `python generate_training_data.py` first
- Check `data/training/` directory exists

### "Model not found" error
- Run `python train_model.py` to create model
- Check `models/` directory has .pkl files

### Poor prediction accuracy
- Ensure you have 365+ days of training data
- Check for data quality issues (missing values)
- Retrain with more diverse weather conditions
- Consider collecting real sensor data

### API rate limit errors
- Free tier: 1000 calls/day
- Wait 60 seconds between calls
- Use forecast data instead of repeated current calls

## 🔮 Future Improvements

1. **Multi-soil support** - Add clay and sandy soil models
2. **Deep learning** - LSTM networks for better time-series
3. **Ensemble predictions** - Combine multiple models
4. **Uncertainty quantification** - Prediction confidence intervals
5. **Real-time learning** - Update model with new sensor data
6. **Mobile app** - Field monitoring interface
7. **IoT integration** - Direct sensor data ingestion

## 📚 References

### Scientific Basis

- **FAO Irrigation Guide**: Penman-Monteith equation
- **USDA Soil Survey**: Loamy soil properties
- **Allen et al. (1998)**: Crop evapotranspiration guidelines

### Data Sources

- [OpenWeatherMap API](https://openweathermap.org/api)
- [NASA SMAP](https://smap.jpl.nasa.gov/) - Satellite soil moisture
- [ISMN](https://ismn.earth/) - Ground station data

## 📝 License

This project is for educational and research purposes.

## 🤝 Contributing

Improvements welcome! Focus areas:
- Real sensor data integration
- Additional soil types
- Model optimization
- Regional climate adaptations

## ⚠️ Disclaimer

This tool provides estimates based on weather models. For critical agricultural decisions, validate with actual soil moisture measurements. Accuracy depends on:
- Quality of training data
- Local soil conditions
- Sensor calibration (if used)

## 📞 Support

For issues or questions:
1. Check troubleshooting section
2. Review error messages carefully
3. Verify all dependencies installed
4. Ensure API key is valid and active

---

**Happy Predicting! 🌱💧**