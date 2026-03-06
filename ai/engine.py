import pandas as pd
from sklearn.ensemble import IsolationForest
import numpy as np

# A very basic rule-based + ML hybrid risk engine for demonstration
# In production, this would use a pre-trained model loaded from disk.

class RiskPredictor:
    def __init__(self):
        # We will train a simple IsolationForest on some dummy baseline data
        # to detect anomalies (outliers).
        self.model = IsolationForest(contamination=0.1, random_state=42)
        self._train_dummy_model()

    def _train_dummy_model(self):
        # Normal vital sign ranges:
        # HR: 60-100, BP_SYS: 90-120, BP_DIA: 60-80, SUGAR: 70-140, TEMP: 36.5-37.5
        np.random.seed(42)
        n_samples = 1000
        hr = np.random.normal(80, 10, n_samples)
        bp_sys = np.random.normal(110, 10, n_samples)
        bp_dia = np.random.normal(70, 5, n_samples)
        sugar = np.random.normal(100, 15, n_samples)
        temp = np.random.normal(37, 0.3, n_samples)

        X = pd.DataFrame({
            'heart_rate': hr,
            'blood_pressure_systolic': bp_sys,
            'blood_pressure_diastolic': bp_dia,
            'blood_sugar': sugar,
            'body_temperature': temp
        })
        self.model.fit(X)

    def analyze_vitals(self, hr: int, bp_sys: int, bp_dia: int, sugar: float, temp: float) -> tuple[float, str]:
        # 1. Rule-based checks for immediate critical ranges
        critical_flags = 0
        if hr < 40 or hr > 130: critical_flags += 1
        if bp_sys < 80 or bp_sys > 180: critical_flags += 1
        if bp_dia < 50 or bp_dia > 110: critical_flags += 1
        if sugar < 50 or sugar > 250: critical_flags += 1
        if temp < 35.0 or temp > 39.5: critical_flags += 1

        if critical_flags >= 2:
            return 95.0, "Critical Risk - Immediate Attention Required"
        elif critical_flags == 1:
            return 75.0, "High Risk - Medical Review Recommended"

        # 2. ML-based anomaly detection
        # Predict returns 1 for normal, -1 for anomaly
        X_new = pd.DataFrame([{
            'heart_rate': hr,
            'blood_pressure_systolic': bp_sys,
            'blood_pressure_diastolic': bp_dia,
            'blood_sugar': sugar,
            'body_temperature': temp
        }])
        
        prediction = self.model.predict(X_new)[0]
        score = self.model.decision_function(X_new)[0]
        
        # Convert score to a 0-100 scale (rough approximation for demo)
        # decision_function returns negative values for anomalies, positive for normal
        normalized_score = max(0, min(100, 50 - (score * 50)))

        if prediction == -1:
            return normalized_score, "Moderate Risk - Abnormal Pattern Detected"
        else:
            return max(0, min(20, normalized_score)), "Normal"

risk_analyzer = RiskPredictor()
