"""
Test Setup Script
Verifies all components are working correctly
"""

import sys
import os


def test_imports():
    """Test if all required packages can be imported"""
    print("Testing package imports...")
    print("-" * 50)
    
    packages = {
        'pandas': 'pandas',
        'numpy': 'numpy',
        'sklearn': 'scikit-learn',
        'xgboost': 'xgboost',
        'matplotlib': 'matplotlib',
        'seaborn': 'seaborn',
        'requests': 'requests',
        'dotenv': 'python-dotenv',
        'joblib': 'joblib',
        'scipy': 'scipy'
    }
    
    failed = []
    for module, package in packages.items():
        try:
            __import__(module)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package}")
            failed.append(package)
    
    print()
    if failed:
        print(f"❌ Missing packages: {', '.join(failed)}")
        print("Install with: pip install -r requirements.txt")
        return False
    else:
        print("✅ All packages installed correctly!")
        return True


def test_environment():
    """Test environment configuration"""
    print("\nTesting environment configuration...")
    print("-" * 50)
    
    if not os.path.exists('.env'):
        print("  ✗ .env file not found")
        print("❌ Create .env file with your OpenWeatherMap API key")
        return False
    
    print("  ✓ .env file exists")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('OPENWEATHER_API_KEY')
    lat = os.getenv('LATITUDE')
    lon = os.getenv('LONGITUDE')
    
    issues = []
    
    if not api_key or api_key == 'your_api_key_here':
        print("  ✗ API key not configured")
        issues.append("Set OPENWEATHER_API_KEY in .env")
    else:
        print(f"  ✓ API key configured ({api_key[:8]}...)")
    
    if not lat or not lon:
        print("  ✗ Location not configured")
        issues.append("Set LATITUDE and LONGITUDE in .env")
    else:
        print(f"  ✓ Location: {lat}, {lon}")
    
    print()
    if issues:
        print("❌ Configuration issues:")
        for issue in issues:
            print(f"   - {issue}")
        return False
    else:
        print("✅ Environment configured correctly!")
        return True


def test_api_connection():
    """Test OpenWeatherMap API connection"""
    print("\nTesting API connection...")
    print("-" * 50)
    
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        import requests
        
        api_key = os.getenv('OPENWEATHER_API_KEY')
        lat = os.getenv('LATITUDE', '7.835')
        lon = os.getenv('LONGITUDE', '125.128')
        
        url = f"http://api.openweathermap.org/data/2.5/weather"
        params = {
            'lat': lat,
            'lon': lon,
            'appid': api_key,
            'units': 'metric'
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 401:
            print("  ✗ Invalid API key")
            print("❌ Check your API key in .env file")
            return False
        elif response.status_code == 429:
            print("  ✗ API rate limit exceeded")
            print("❌ Wait a few minutes and try again")
            return False
        elif response.status_code != 200:
            print(f"  ✗ API error: {response.status_code}")
            print(f"❌ API returned error: {response.text}")
            return False
        
        data = response.json()
        print(f"  ✓ API connection successful!")
        print(f"  ✓ Location: {data['name']}")
        print(f"  ✓ Temperature: {data['main']['temp']}°C")
        print(f"  ✓ Humidity: {data['main']['humidity']}%")
        
        print("\n✅ API working correctly!")
        return True
        
    except requests.exceptions.Timeout:
        print("  ✗ Connection timeout")
        print("❌ Check your internet connection")
        return False
    except requests.exceptions.ConnectionError:
        print("  ✗ Connection failed")
        print("❌ Check your internet connection")
        return False
    except Exception as e:
        print(f"  ✗ Unexpected error: {e}")
        print("❌ API test failed")
        return False


def test_file_structure():
    """Test if all required files exist"""
    print("\nTesting file structure...")
    print("-" * 50)
    
    required_files = [
        'weather_collector.py',
        'feature_engineering.py',
        'generate_training_data.py',
        'train_model.py',
        'predict_soil_moisture.py',
        'requirements.txt'
    ]
    
    missing = []
    for file in required_files:
        if os.path.exists(file):
            print(f"  ✓ {file}")
        else:
            print(f"  ✗ {file}")
            missing.append(file)
    
    print()
    if missing:
        print(f"❌ Missing files: {', '.join(missing)}")
        return False
    else:
        print("✅ All required files present!")
        return True


def test_directories():
    """Test if required directories exist"""
    print("\nTesting directory structure...")
    print("-" * 50)
    
    directories = ['data', 'data/raw', 'data/processed', 'data/training', 'models']
    
    for dir_path in directories:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)
            print(f"  + Created {dir_path}/")
        else:
            print(f"  ✓ {dir_path}/")
    
    print("\n✅ Directory structure ready!")
    return True


def test_model_files():
    """Check if model has been trained"""
    print("\nChecking model status...")
    print("-" * 50)
    
    model_files = [
        'models/soil_moisture_model.pkl',
        'models/scaler.pkl',
        'models/feature_names.pkl',
        'models/model_metadata.json'
    ]
    
    trained = True
    for file in model_files:
        if os.path.exists(file):
            print(f"  ✓ {file}")
        else:
            print(f"  - {file} (not yet created)")
            trained = False
    
    print()
    if trained:
        print("✅ Model is trained and ready!")
    else:
        print("ℹ️  Model not yet trained - run train_model.py")
    
    return True  # Not a failure, just informational


def test_training_data():
    """Check if training data exists"""
    print("\nChecking training data...")
    print("-" * 50)
    
    data_file = 'data/training/soil_moisture_training_data.csv'
    
    if os.path.exists(data_file):
        import pandas as pd
        try:
            df = pd.read_csv(data_file)
            print(f"  ✓ Training data exists")
            print(f"  ✓ Records: {len(df)}")
            print(f"  ✓ Features: {len(df.columns)}")
            print("\n✅ Training data ready!")
            return True
        except Exception as e:
            print(f"  ✗ Error reading training data: {e}")
            print("❌ Training data corrupted - regenerate")
            return False
    else:
        print(f"  - {data_file} (not yet created)")
        print("\nℹ️  Training data not yet generated - run generate_training_data.py")
        return True  # Not a failure, just informational


def run_all_tests():
    """Run all tests and provide summary"""
    print("="*70)
    print("  SOIL MOISTURE PREDICTION SYSTEM - SETUP TEST")
    print("="*70)
    
    tests = [
        ("Package Installation", test_imports),
        ("Environment Configuration", test_environment),
        ("File Structure", test_file_structure),
        ("Directory Structure", test_directories),
        ("API Connection", test_api_connection),
        ("Training Data", test_training_data),
        ("Model Status", test_model_files),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*70)
    print("  TEST SUMMARY")
    print("="*70 + "\n")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {test_name}")
    
    print(f"\n  Score: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
        print("\nYour system is ready to use!")
        print("\nNext steps:")
        print("  1. Run: python generate_training_data.py")
        print("  2. Run: python train_model.py")
        print("  3. Run: python predict_soil_moisture.py")
        print("\nOr use main.py for guided setup.")
    else:
        print("\n⚠️  SOME TESTS FAILED")
        print("\nPlease fix the issues above and run this test again.")
        print("Run: python test_setup.py")
    
    print("\n" + "="*70)
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)