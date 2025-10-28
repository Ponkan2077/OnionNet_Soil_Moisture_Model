# 🚀 Quick Start Guide - 5 Minutes to First Prediction

## Step 1: Get OpenWeatherMap API Key (2 minutes)

1. Go to https://openweathermap.org/api
2. Click "Sign Up" (top right)
3. Fill in email, username, password
4. Verify your email
5. Go to "API keys" tab
6. Copy your API key (looks like: `a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6`)

**Free Tier Includes:**
- 1,000 API calls per day
- Current weather data
- 5-day forecast
- Perfect for this project!

---

## Step 2: Setup Project (1 minute)

```bash
# Create project folder
mkdir soil-moisture-predictor
cd soil-moisture-predictor

# Download all Python files:
# - main.py
# - weather_collector.py
# - feature_engineering.py
# - generate_training_data.py
# - train_model.py
# - predict_soil_moisture.py
# - requirements.txt

# Install dependencies
pip install -r requirements.txt
```

---

## Step 3: Configure API Key (30 seconds)

Create `.env` file in project folder:

```env
OPENWEATHER_API_KEY=paste_your_api_key_here
LATITUDE=7.835
LONGITUDE=125.128
SOIL_TYPE=loamy
```

**For your location:**
- Get coordinates from Google Maps (right-click → coordinates)
- Replace LATITUDE and LONGITUDE values

---

## Step 4: Run Complete Setup (2 minutes)

### Option A: Automated (Easiest)

```bash
python main.py
```

Then select option **6** (Run Complete Pipeline)

This will:
1. ✓ Check environment
2. ✓ Generate training data (1 year)
3. ✓ Train model (4 algorithms)
4. ✓ Make first prediction

### Option B: Manual (Step by Step)

```bash
# Generate training data
python generate_training_data.py

# Train model
python train_model.py

# Make prediction
python predict_soil_moisture.py
```

---

## Step 5: Get Your First Prediction! (10 seconds)

Run predictions anytime:

```bash
python predict_soil_moisture.py
```

**Output will look like:**

```
====================================================================
CURRENT SOIL MOISTURE PREDICTION
====================================================================

📍 Location: 7.835, 125.128
⏰ Time: 2025-10-28 14:30:00

🌱 Predicted Soil Moisture: 24.3%

Status: 🟡 MODERATE - Monitor closely
Advice: Soil moisture is acceptable but trending dry.

📊 Current Weather Conditions:
   Temperature: 28.5°C
   Humidity: 75.2%
   Wind Speed: 2.3 m/s
   Weather: scattered clouds

💧 Water Balance:
   Evapotranspiration: 4.2 mm/day
   7-day Rainfall: 15.3 mm
   Days Since Rain: 2
====================================================================
```

---

## 🎯 Understanding Results

| Moisture % | What It Means | Action |
|------------|---------------|--------|
| < 15% | 🔴 VERY DRY | Water immediately! |
| 15-20% | 🟠 DRY | Plan irrigation |
| 20-28% | 🟡 MODERATE | Monitor daily |
| 28-35% | 🟢 OPTIMAL | Perfect! |
| > 35% | 🔵 WET | Skip watering |

---

## 📱 Daily Usage

### Get Current Moisture
```bash
python predict_soil_moisture.py
# Select option 1
```

### Get 5-Day Forecast
```bash
python predict_soil_moisture.py
# Select option 2
```

### Get Both
```bash
python predict_soil_moisture.py
# Select option 3
```

---

## 🔄 Automated Collection (Optional)

### Windows (Task Scheduler)
1. Open Task Scheduler
2. Create Basic Task
3. Name: "Soil Moisture Data Collection"
4. Trigger: Daily at 6 AM, 12 PM, 6 PM
5. Action: Start program
   - Program: `python`
   - Arguments: `weather_collector.py`
   - Start in: `C:\path\to\soil-moisture-predictor`

### Linux/Mac (Crontab)
```bash
# Edit crontab
crontab -e

# Add line (runs every 3 hours):
0 */3 * * * cd /path/to/soil-moisture-predictor && python weather_collector.py
```

---

## 🐛 Troubleshooting

### "No module named 'X'" error
```bash
pip install -r requirements.txt
```

### "API key not found" error
- Check `.env` file is in project root folder
- Verify your API key is correct (no spaces)
- Make sure file is named `.env` exactly (with the dot)

### "Training data not found" error
```bash
python generate_training_data.py
```

### "Model not found" error
```bash
python train_model.py
```

### Predictions seem wrong
- Wait 10 minutes for API key to activate (new accounts)
- Check your coordinates are correct
- Ensure you have internet connection
- Try regenerating training data

---

## 📊 What Gets Created

After setup, you'll have:

```
soil-moisture-predictor/
├── data/
│   ├── raw/                    # Weather data from API
│   ├── processed/              # Engineered features
│   └── training/               # 1-year training dataset
│       └── soil_moisture_training_data.csv
├── models/
│   ├── soil_moisture_model.pkl # Trained model
│   ├── scaler.pkl             # Feature scaler
│   ├── feature_names.pkl      # Model features
│   ├── model_metadata.json    # Model info
│   ├── prediction_plot.png    # Performance visualization
│   └── feature_importance.png # Top features chart
└── .env                        # Your configuration
```

---

## 🎓 Next Steps

1. **Run daily predictions** - Track soil moisture trends
2. **Collect real data** - Add soil moisture sensors for accuracy
3. **Automate irrigation** - Integrate with smart watering system
4. **Expand coverage** - Train models for other locations
5. **Share results** - Help other farmers in your area

---

## 💡 Pro Tips

### Better Predictions
- Run for at least 2 weeks to see patterns
- Compare predictions with actual soil feel/measurements
- Note when predictions are most accurate
- Retrain monthly with new data

### Save Data
All predictions are stored in `data/raw/weather_data.csv`
- Track trends over time
- Export to Excel for analysis
- Share with agronomists

### Multiple Locations
Create separate folders:
```
my-farms/
├── field-1/  (copy all files here)
├── field-2/  (copy all files here)
└── field-3/  (copy all files here)
```

Edit each `.env` with different coordinates.

---

## ✅ Success Checklist

- [ ] OpenWeatherMap account created
- [ ] API key obtained and added to `.env`
- [ ] All Python files downloaded
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Training data generated (2,920 records)
- [ ] Model trained (RMSE < 5%)
- [ ] First prediction successful
- [ ] Results make sense for your location

---

## 🆘 Need Help?

1. **Check error message carefully** - Often tells exactly what's wrong
2. **Verify all files present** - Need all 6 Python files + requirements.txt
3. **Confirm API key active** - Test at https://openweathermap.org/api
4. **Review README.md** - More detailed troubleshooting

---

## 🎉 You're Ready!

Your soil moisture prediction system is running!

**Remember:**
- Predictions are estimates (±2-4%)
- Validate with actual measurements when possible
- Works best after 2+ weeks of local data
- Free API = 1000 calls/day = ~40 per hour max

**Happy farming! 🌱💧🌾**