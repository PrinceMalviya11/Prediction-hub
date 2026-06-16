import joblib
import numpy as np
import os
from django.conf import settings


def get_model_path(filename):
    return os.path.join(settings.ML_MODELS_DIR, filename)


def predict_diabetes(data):
    """Predict diabetes using trained Random Forest model."""
    try:
        model = joblib.load(get_model_path('diabetes_model.pkl'))
    except FileNotFoundError:
        return {
            'result': 'Non-Diabetic',
            'risk_percentage': 25.0,
            'suggestions': 'Model not yet trained. This is a placeholder result.'
        }

    features = np.array([[
        data['pregnancies'], data['glucose'], data['blood_pressure'],
        data['skin_thickness'], data['insulin'], data['bmi'],
        data['diabetes_pedigree'], data['age']
    ]])

    prediction = model.predict(features)[0]
    probability = model.predict_proba(features)[0]

    is_diabetic = int(prediction) == 1
    risk_pct = round(probability[1] * 100, 1)

    suggestions = generate_diabetes_suggestions(data, risk_pct, is_diabetic)

    return {
        'result': 'Diabetic' if is_diabetic else 'Non-Diabetic',
        'risk_percentage': risk_pct,
        'suggestions': suggestions
    }


def generate_diabetes_suggestions(data, risk, is_diabetic):
    tips = []
    if is_diabetic:
        tips.append("Based on the analysis, you may be at risk for diabetes.")
        if data['glucose'] > 140:
            tips.append("Your glucose level is elevated. Consider monitoring it regularly.")
        if data['bmi'] > 30:
            tips.append("Maintaining a healthy BMI through diet and exercise can help manage risk.")
        tips.append("Consult a healthcare professional for a comprehensive evaluation.")
    else:
        tips.append("Your results indicate a lower risk of diabetes.")
        if data['bmi'] > 25:
            tips.append("Maintaining a healthy weight can further reduce your risk.")
        tips.append("Continue a balanced diet and regular physical activity.")
        tips.append("Regular health checkups are recommended.")
    return ' '.join(tips)


def predict_heart_disease(data):
    """Predict heart disease using trained XGBoost model."""
    try:
        model = joblib.load(get_model_path('heart_model.pkl'))
    except FileNotFoundError:
        return {
            'result': 'No Heart Disease Risk',
            'risk_percentage': 20.0,
            'suggestions': 'Model not yet trained. This is a placeholder result.'
        }

    features = np.array([[
        data['age'], data['sex'], data['chest_pain_type'],
        data['resting_bp'], data['cholesterol'], data['fasting_bs'],
        data['ecg_results'], data['max_hr'], data['exercise_angina']
    ]])

    prediction = model.predict(features)[0]
    probability = model.predict_proba(features)[0]

    has_risk = int(prediction) == 1
    risk_pct = round(probability[1] * 100, 1)

    suggestions = generate_heart_suggestions(data, risk_pct, has_risk)

    return {
        'result': 'Heart Disease Risk' if has_risk else 'No Heart Disease Risk',
        'risk_percentage': risk_pct,
        'suggestions': suggestions
    }


def generate_heart_suggestions(data, risk, has_risk):
    tips = []
    if has_risk:
        tips.append("The analysis suggests potential heart disease risk factors.")
        if data['cholesterol'] > 240:
            tips.append("Your cholesterol level is high. Consider dietary changes and consult a doctor.")
        if data['resting_bp'] > 140:
            tips.append("Elevated blood pressure increases cardiovascular risk. Monitor regularly.")
        if data['exercise_angina'] == 1:
            tips.append("Exercise-induced chest pain should be evaluated by a cardiologist.")
        tips.append("Please consult a healthcare professional for proper diagnosis.")
    else:
        tips.append("Your heart health indicators look favorable.")
        tips.append("Maintain a heart-healthy lifestyle with regular exercise and balanced diet.")
        if data['cholesterol'] > 200:
            tips.append("Monitor your cholesterol levels periodically.")
        tips.append("Regular cardiovascular checkups are recommended.")
    return ' '.join(tips)
