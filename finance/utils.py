import joblib
import numpy as np
import os
from django.conf import settings


def get_model_path(filename):
    return os.path.join(settings.ML_MODELS_DIR, filename)


def predict_loan(data):
    """Predict loan approval using trained Random Forest model."""
    try:
        model = joblib.load(get_model_path('loan_model.pkl'))
    except FileNotFoundError:
        return {
            'result': 'Approved',
            'probability': 75.0,
            'score': 72.0,
            'recommendation': 'Model not yet trained. This is a placeholder result.'
        }

    features = np.array([[
        data['gender'], data['married'], data['dependents'],
        data['education'], data['self_employed'],
        data['applicant_income'], data['coapplicant_income'],
        data['loan_amount'], data['loan_term'],
        data['credit_history'], data['property_area']
    ]])

    prediction = model.predict(features)[0]
    probability = model.predict_proba(features)[0]

    approved = int(prediction) == 1
    approval_prob = round(probability[1] * 100, 1)
    eligibility_score = round(min(approval_prob * 1.1, 100), 1)

    if approved:
        recommendation = generate_loan_recommendation(data, approval_prob, True)
    else:
        recommendation = generate_loan_recommendation(data, approval_prob, False)

    return {
        'result': 'Approved' if approved else 'Rejected',
        'probability': approval_prob,
        'score': eligibility_score,
        'recommendation': recommendation
    }


def generate_loan_recommendation(data, prob, approved):
    tips = []
    if approved:
        tips.append("Your loan application has a high chance of approval.")
        if data['credit_history'] == 1:
            tips.append("Your good credit history strongly supports your application.")
        if data['applicant_income'] > 10000:
            tips.append("Your strong income demonstrates good repayment capacity.")
    else:
        if data['credit_history'] == 0:
            tips.append("Improving your credit history would significantly increase approval chances.")
        if data['applicant_income'] < 3000:
            tips.append("Increasing your income or adding a co-applicant could help.")
        if data['loan_amount'] > 300:
            tips.append("Consider applying for a smaller loan amount.")
        tips.append("Building a stronger financial profile will improve future applications.")
    return ' '.join(tips)


def predict_credit_card(data):
    """Predict credit card approval using trained model."""
    try:
        model = joblib.load(get_model_path('credit_card_model.pkl'))
    except FileNotFoundError:
        return {
            'result': 'Approved',
            'risk_score': 35.0,
            'approval_percentage': 70.0,
        }

    features = np.array([[
        data['age'], data['annual_income'], data['employment_status'],
        data['family_status'], data['housing_type'],
        data['education_level'], data['existing_credit']
    ]])

    prediction = model.predict(features)[0]
    probability = model.predict_proba(features)[0]

    approved = int(prediction) == 1
    approval_pct = round(probability[1] * 100, 1)
    risk_score = round((1 - probability[1]) * 100, 1)

    return {
        'result': 'Approved' if approved else 'Rejected',
        'risk_score': risk_score,
        'approval_percentage': approval_pct,
    }
