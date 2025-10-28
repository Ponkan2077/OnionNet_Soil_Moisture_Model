"""
Train Soil Moisture Prediction Model
Trains and evaluates multiple ML models for loamy soil
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import TimeSeriesSplit, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import xgboost as xgb
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import json
import os
from datetime import datetime


class SoilMoistureModelTrainer:
    """Train and evaluate soil moisture prediction models"""
    
    def __init__(self):
        self.models = {}
        self.best_model = None
        self.scaler = StandardScaler()
        self.feature_names = None
        self.results = {}
        
    def load_training_data(self, filepath='data/training/soil_moisture_training_data.csv'):
        """Load training dataset"""
        print(f"Loading training data from {filepath}...")
        df = pd.read_csv(filepath)
        print(f"✓ Loaded {len(df)} records")
        return df
    
    def prepare_features(self, df):
        """Prepare feature matrix and target variable"""
        # Define features to use
        feature_columns = [
            'temperature', 'humidity', 'pressure', 'wind_speed',
            'cloudiness', 'rain_3h', 'rain_24h', 'rain_3day', 'rain_7day',
            'et0', 'et0_hargreaves', 'et0_penman', 'et0_cumulative_7day',
            'vpd', 'days_since_rain', 'rain_intensity',
            'soil_water_deficit', 'water_stress_index',
            'temp_humidity_interaction', 'et0_rain_ratio',
            'day_of_year', 'month', 'hour', 'day_sin', 'day_cos'
        ]
        
        # Select only available features
        available_features = [col for col in feature_columns if col in df.columns]
        
        X = df[available_features].copy()
        y = df['soil_moisture'].copy()
        
        # Handle any NaN values
        X = X.fillna(X.mean())
        
        self.feature_names = available_features
        
        print(f"✓ Prepared {len(available_features)} features")
        print(f"  Features: {', '.join(available_features[:5])}...")
        
        return X, y
    
    def initialize_models(self):
        """Initialize ML models"""
        self.models = {
            'Random Forest': RandomForestRegressor(
                n_estimators=200,
                max_depth=15,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            ),
            'XGBoost': xgb.XGBRegressor(
                n_estimators=200,
                max_depth=8,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=42,
                n_jobs=-1
            ),
            'Gradient Boosting': GradientBoostingRegressor(
                n_estimators=200,
                max_depth=8,
                learning_rate=0.1,
                subsample=0.8,
                random_state=42
            ),
            'Ridge': Ridge(
                alpha=1.0,
                random_state=42
            )
        }
    
    def train_and_evaluate(self, X, y):
        """Train all models and evaluate using time-series cross-validation"""
        print("\nTraining models with time-series CV...")
        print("-" * 60)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Time series cross-validation
        tscv = TimeSeriesSplit(n_splits=5)
        
        self.initialize_models()
        
        for name, model in self.models.items():
            print(f"\n{name}:")
            print("  Training...", end=" ")
            
            # Cross-validation scores
            cv_scores = cross_val_score(
                model, X_scaled, y, 
                cv=tscv, 
                scoring='neg_mean_squared_error',
                n_jobs=-1
            )
            
            cv_rmse = np.sqrt(-cv_scores.mean())
            
            # Train on full dataset for final model
            model.fit(X_scaled, y)
            
            # Predictions
            y_pred = model.predict(X_scaled)
            
            # Metrics
            rmse = np.sqrt(mean_squared_error(y, y_pred))
            mae = mean_absolute_error(y, y_pred)
            r2 = r2_score(y, y_pred)
            
            self.results[name] = {
                'rmse': rmse,
                'mae': mae,
                'r2': r2,
                'cv_rmse': cv_rmse
            }
            
            print("✓")
            print(f"  RMSE: {rmse:.2f}%, MAE: {mae:.2f}%, R²: {r2:.3f}")
            print(f"  CV RMSE: {cv_rmse:.2f}%")
        
        # Select best model
        best_name = min(self.results.items(), key=lambda x: x[1]['rmse'])[0]
        self.best_model = self.models[best_name]
        
        print("\n" + "="*60)
        print(f"Best Model: {best_name} (RMSE: {self.results[best_name]['rmse']:.2f}%)")
        print("="*60)
        
        return best_name
    
    def save_model(self, model_name='soil_moisture_model'):
        """Save trained model and metadata"""
        os.makedirs('models', exist_ok=True)
        
        # Save model
        model_path = f'models/{model_name}.pkl'
        joblib.dump(self.best_model, model_path)
        print(f"\n✓ Model saved to {model_path}")
        
        # Save scaler
        scaler_path = 'models/scaler.pkl'
        joblib.dump(self.scaler, scaler_path)
        print(f"✓ Scaler saved to {scaler_path}")
        
        # Save feature names
        features_path = 'models/feature_names.pkl'
        joblib.dump(self.feature_names, features_path)
        print(f"✓ Feature names saved to {features_path}")
        
        # Save metadata
        metadata = {
            'training_date': datetime.now().isoformat(),
            'model_type': str(type(self.best_model).__name__),
            'n_features': len(self.feature_names),
            'features': self.feature_names,
            'performance': self.results,
            'soil_type': 'loamy',
            'target_range': [15, 45]  # % volumetric
        }
        
        metadata_path = 'models/model_metadata.json'
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        print(f"✓ Metadata saved to {metadata_path}")
    
    def plot_results(self, X, y):
        """Generate visualization plots"""
        print("\nGenerating plots...")
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Predictions
        y_pred = self.best_model.predict(X_scaled)
        
        # Create figure with subplots
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # 1. Actual vs Predicted
        axes[0, 0].scatter(y, y_pred, alpha=0.5, s=20)
        axes[0, 0].plot([y.min(), y.max()], [y.min(), y.max()], 'r--', lw=2)
        axes[0, 0].set_xlabel('Actual Soil Moisture (%)', fontsize=12)
        axes[0, 0].set_ylabel('Predicted Soil Moisture (%)', fontsize=12)
        axes[0, 0].set_title('Actual vs Predicted', fontsize=14, fontweight='bold')
        axes[0, 0].grid(True, alpha=0.3)
        
        # Add R² text
        r2 = r2_score(y, y_pred)
        axes[0, 0].text(0.05, 0.95, f'R² = {r2:.3f}', 
                       transform=axes[0, 0].transAxes,
                       verticalalignment='top',
                       bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        # 2. Residuals
        residuals = y - y_pred
        axes[0, 1].scatter(y_pred, residuals, alpha=0.5, s=20)
        axes[0, 1].axhline(y=0, color='r', linestyle='--', lw=2)
        axes[0, 1].set_xlabel('Predicted Soil Moisture (%)', fontsize=12)
        axes[0, 1].set_ylabel('Residuals (%)', fontsize=12)
        axes[0, 1].set_title('Residual Plot', fontsize=14, fontweight='bold')
        axes[0, 1].grid(True, alpha=0.3)
        
        # 3. Error distribution
        axes[1, 0].hist(residuals, bins=50, edgecolor='black', alpha=0.7)
        axes[1, 0].axvline(x=0, color='r', linestyle='--', lw=2)
        axes[1, 0].set_xlabel('Prediction Error (%)', fontsize=12)
        axes[1, 0].set_ylabel('Frequency', fontsize=12)
        axes[1, 0].set_title('Error Distribution', fontsize=14, fontweight='bold')
        axes[1, 0].grid(True, alpha=0.3, axis='y')
        
        # Add RMSE text
        rmse = np.sqrt(mean_squared_error(y, y_pred))
        axes[1, 0].text(0.05, 0.95, f'RMSE = {rmse:.2f}%', 
                       transform=axes[1, 0].transAxes,
                       verticalalignment='top',
                       bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        # 4. Model comparison
        model_names = list(self.results.keys())
        rmse_values = [self.results[m]['rmse'] for m in model_names]
        
        bars = axes[1, 1].bar(range(len(model_names)), rmse_values, 
                             color=['green' if m == str(type(self.best_model).__name__) 
                                   else 'steelblue' for m in model_names])
        axes[1, 1].set_xticks(range(len(model_names)))
        axes[1, 1].set_xticklabels(model_names, rotation=45, ha='right')
        axes[1, 1].set_ylabel('RMSE (%)', fontsize=12)
        axes[1, 1].set_title('Model Comparison', fontsize=14, fontweight='bold')
        axes[1, 1].grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for i, bar in enumerate(bars):
            height = bar.get_height()
            axes[1, 1].text(bar.get_x() + bar.get_width()/2., height,
                           f'{height:.2f}%',
                           ha='center', va='bottom', fontsize=10)
        
        plt.tight_layout()
        plot_path = 'models/prediction_plot.png'
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print(f"✓ Plots saved to {plot_path}")
        plt.close()
        
        # Feature importance plot
        self.plot_feature_importance()
    
    def plot_feature_importance(self):
        """Plot feature importance"""
        if hasattr(self.best_model, 'feature_importances_'):
            importances = self.best_model.feature_importances_
            indices = np.argsort(importances)[::-1][:15]  # Top 15
            
            plt.figure(figsize=(12, 8))
            plt.barh(range(len(indices)), importances[indices], color='steelblue')
            plt.yticks(range(len(indices)), 
                      [self.feature_names[i] for i in indices])
            plt.xlabel('Importance', fontsize=12)
            plt.ylabel('Feature', fontsize=12)
            plt.title('Top 15 Feature Importance', fontsize=14, fontweight='bold')
            plt.grid(True, alpha=0.3, axis='x')
            plt.tight_layout()
            
            importance_path = 'models/feature_importance.png'
            plt.savefig(importance_path, dpi=300, bbox_inches='tight')
            print(f"✓ Feature importance saved to {importance_path}")
            plt.close()


def main():
    """Main training pipeline"""
    print("="*70)
    print("  SOIL MOISTURE PREDICTION MODEL TRAINING")
    print("  For Loamy Soil - Machine Learning Pipeline")
    print("="*70)
    
    trainer = SoilMoistureModelTrainer()
    
    # Load data
    df = trainer.load_training_data()
    
    # Prepare features
    print("\nPreparing features...")
    X, y = trainer.prepare_features(df)
    
    # Train and evaluate
    best_model_name = trainer.train_and_evaluate(X, y)
    
    # Save model
    trainer.save_model()
    
    # Generate plots
    trainer.plot_results(X, y)
    
    print("\n" + "="*70)
    print("  TRAINING COMPLETE!")
    print("="*70)
    print("\nModel files created:")
    print("  ✓ models/soil_moisture_model.pkl")
    print("  ✓ models/scaler.pkl")
    print("  ✓ models/feature_names.pkl")
    print("  ✓ models/model_metadata.json")
    print("  ✓ models/prediction_plot.png")
    print("  ✓ models/feature_importance.png")
    print("\nYou can now run predict_soil_moisture.py to make predictions!")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()