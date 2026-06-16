import joblib
import numpy as np
import os
import json
from django.conf import settings


def get_model_path(filename):
    return os.path.join(settings.ML_MODELS_DIR, filename)


def predict_placement(data):
    """Predict student placement using trained Random Forest model."""
    try:
        model = joblib.load(get_model_path('placement_model.pkl'))
    except FileNotFoundError:
        return {
            'result': 'Placed',
            'probability': 72.0,
            'suggestions': 'Model not yet trained. This is a placeholder result.'
        }

    features = np.array([[
        data['ssc_percentage'], data['hsc_percentage'],
        data['degree_percentage'], data['work_experience'],
        data['aptitude_score'], data['communication_skills']
    ]])

    prediction = model.predict(features)[0]
    probability = model.predict_proba(features)[0]

    placed = int(prediction) == 1
    placement_prob = round(probability[1] * 100, 1)

    suggestions = generate_placement_suggestions(data, placement_prob, placed)

    return {
        'result': 'Placed' if placed else 'Not Placed',
        'probability': placement_prob,
        'suggestions': suggestions
    }


def generate_placement_suggestions(data, prob, placed):
    tips = []
    if placed:
        tips.append("Your profile shows strong placement potential!")
        if data['aptitude_score'] > 80:
            tips.append("Excellent aptitude score — maintain this edge.")
        if data['work_experience'] == 1:
            tips.append("Your work experience gives you a competitive advantage.")
    else:
        if data['degree_percentage'] < 65:
            tips.append("Focus on improving your academic performance.")
        if data['aptitude_score'] < 60:
            tips.append("Practice aptitude tests to improve your scores.")
        if data['communication_skills'] < 6:
            tips.append("Strengthen communication skills through practice and public speaking.")
        if data['work_experience'] == 0:
            tips.append("Gaining internship or project experience can significantly help.")
        tips.append("Consider taking additional certifications in your domain.")
    return ' '.join(tips)


def recommend_career(data):
    """Recommend careers using trained KNN model."""
    try:
        model = joblib.load(get_model_path('career_model.pkl'))
        label_encoder = joblib.load(get_model_path('career_label_encoder.pkl'))
    except FileNotFoundError:
        return {
            'careers': [
                {'name': 'Software Engineer', 'match': 85},
                {'name': 'Data Scientist', 'match': 78},
                {'name': 'Full Stack Developer', 'match': 72},
            ]
        }

    features = np.array([[
        data['coding_skills'], data['analytical_skills'],
        data['communication_skills'], data['creativity_skills'],
        data['programming_knowledge'], data['math_skills'],
        data['domain_interest'], data['academic_performance']
    ]])

    # Get probabilities for all classes
    probabilities = model.predict_proba(features)[0]

    # Get top 5 career recommendations
    top_indices = np.argsort(probabilities)[::-1][:5]
    careers = []
    for idx in top_indices:
        career_name = label_encoder.inverse_transform([idx])[0]
        match_pct = round(probabilities[idx] * 100, 1)
        if match_pct > 0:
            careers.append({
                'name': career_name,
                'match': match_pct
            })

    return {'careers': careers}
