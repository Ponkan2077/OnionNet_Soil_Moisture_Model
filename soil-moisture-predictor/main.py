"""
Main Orchestrator for Soil Moisture Prediction System
Complete pipeline from setup to prediction
"""

import os
import sys
from pathlib import Path


def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")


def check_environment():
    """Check if environment is properly configured"""
    print_header("Checking Environment")
    
    issues = []
    
    # Check .env file
    if not os.path.exists('.env'):
        issues.append("❌ .env file not found")
        print("Creating .env template...")
        with open('.env', 'w') as f:
            f.write("OPENWEATHER_API_KEY=your_api_key_here\n")
            f.write("LATITUDE=7.835\n")
            f.write("LONGITUDE=125.128\n")
            f.write("SOIL_TYPE=loamy\n")
        print("✓ .env template created. Please add your API key.")
        issues.append("⚠️  Please edit .env with your OpenWeatherMap API key")
    else:
        print("✓ .env file found")
        
        # Check API key
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv('OPENWEATHER_API_KEY')
        if not api_key or api_key == 'your_api_key_here':
            issues.append("❌ OpenWeatherMap API key not set in .env")
        else:
            print(f"✓ API key configured")
    
    # Check required packages
    print("\nChecking required packages...")
    required_packages = [
        'pandas', 'numpy', 'sklearn', 'xgboost', 
        'requests', 'matplotlib', 'seaborn', 'joblib'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('sklearn', 'sklearn'))
            print(f"  ✓ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"  ❌ {package}")
    
    if missing_packages:
        issues.append(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("\nInstall missing packages with:")
        print("  pip install -r requirements.txt")
    
    # Check directories
    print("\nChecking directories...")
    dirs = ['data', 'data/raw', 'data/processed', 'data/training', 'models']
    for dir_path in dirs:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)
            print(f"  ✓ Created {dir_path}/")
        else:
            print(f"  ✓ {dir_path}/ exists")
    
    # Summary
    if issues:
        print("\n⚠️  Issues found:")
        for issue in issues:
            print(f"  {issue}")
        return False
    else:
        print("\n✅ Environment check passed!")
        return True


def generate_training_data():
    """Generate synthetic training data"""
    print_header("Generating Training Data")
    
    if os.path.exists('data/training/soil_moisture_training_data.csv'):
        response = input("Training data already exists. Regenerate? (y/n): ")
        if response.lower() != 'y':
            print("Skipping data generation.")
            return True
    
    try:
        from generate_training_data import main as gen_main
        gen_main()
        return True
    except Exception as e:
        print(f"❌ Error generating training data: {e}")
        return False


def train_model():
    """Train the prediction model"""
    print_header("Training Model")
    
    if not os.path.exists('data/training/soil_moisture_training_data.csv'):
        print("❌ Training data not found. Run data generation first.")
        return False
    
    if os.path.exists('models/soil_moisture_model.pkl'):
        response = input("Model already exists. Retrain? (y/n): ")
        if response.lower() != 'y':
            print("Skipping model training.")
            return True
    
    try:
        from train_model import main as train_main
        train_main()
        return True
    except Exception as e:
        print(f"❌ Error training model: {e}")
        return False


def make_predictions():
    """Make soil moisture predictions"""
    print_header("Making Predictions")
    
    if not os.path.exists('models/soil_moisture_model.pkl'):
        print("❌ Trained model not found. Run training first.")
        return False
    
    try:
        from predict_soil_moisture import main as predict_main
        predict_main()
        return True
    except Exception as e:
        print(f"❌ Error making predictions: {e}")
        return False


def collect_weather_data():
    """Collect current weather data"""
    print_header("Collecting Weather Data")
    
    try:
        from weather_collector import main as collect_main
        collect_main()
        return True
    except Exception as e:
        print(f"❌ Error collecting weather data: {e}")
        return False


def show_menu():
    """Display main menu"""
    print_header("Soil Moisture Prediction System - Main Menu")
    print("1. Check Environment Setup")
    print("2. Generate Training Data (1 year synthetic data)")
    print("3. Train Model")
    print("4. Make Predictions (Current & Forecast)")
    print("5. Collect Weather Data Only")
    print("6. Run Complete Pipeline (All steps)")
    print("7. Quick Predict (skip setup checks)")
    print("0. Exit")
    print()


def run_complete_pipeline():
    """Run the complete pipeline"""
    print_header("Running Complete Pipeline")
    
    steps = [
        ("Environment Check", check_environment),
        ("Generate Training Data", generate_training_data),
        ("Train Model", train_model),
        ("Make Predictions", make_predictions)
    ]
    
    for step_name, step_func in steps:
        print(f"\n▶️  {step_name}...")
        if not step_func():
            print(f"\n❌ Pipeline stopped at: {step_name}")
            print("Please fix the issues and try again.")
            return False
    
    print_header("Pipeline Complete! ✅")
    print("Your soil moisture prediction system is ready to use!")
    print("\nNext steps:")
    print("  • Run option 4 anytime to get new predictions")
    print("  • Set up automated weather collection (see README)")
    print("  • Collect real sensor data to improve accuracy")
    return True


def main():
    """Main program loop"""
    print_header("🌱 Soil Moisture Prediction System 💧")
    print("For Loamy Soil - Philippines Climate")
    
    while True:
        show_menu()
        
        try:
            choice = input("Select option (0-7): ").strip()
            
            if choice == '0':
                print("\nThank you for using Soil Moisture Prediction System!")
                print("Happy farming! 🌾\n")
                break
            
            elif choice == '1':
                check_environment()
                input("\nPress Enter to continue...")
            
            elif choice == '2':
                generate_training_data()
                input("\nPress Enter to continue...")
            
            elif choice == '3':
                train_model()
                input("\nPress Enter to continue...")
            
            elif choice == '4':
                make_predictions()
                input("\nPress Enter to continue...")
            
            elif choice == '5':
                collect_weather_data()
                input("\nPress Enter to continue...")
            
            elif choice == '6':
                run_complete_pipeline()
                input("\nPress Enter to continue...")
            
            elif choice == '7':
                if os.path.exists('models/soil_moisture_model.pkl'):
                    make_predictions()
                else:
                    print("❌ Model not found. Run option 6 first.")
                input("\nPress Enter to continue...")
            
            else:
                print("Invalid option. Please select 0-7.")
                input("\nPress Enter to continue...")
        
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()