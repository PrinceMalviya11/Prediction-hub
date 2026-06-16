from django.db import migrations


RULES = {
    'Loan Approval': {
        'positive': [
            'Maintain a good credit history.',
            'Pay EMIs on time.',
            'Avoid taking multiple loans simultaneously.',
            'Monitor your credit score regularly.',
        ],
        'negative': [
            'Improve your credit score.',
            'Reduce the requested loan amount.',
            'Add a co-applicant with stable income.',
            'Clear existing debts before reapplying.',
        ],
    },
    'Credit Card Approval': {
        'positive': [
            'Pay credit card bills on time.',
            'Keep credit utilization below 30%.',
            'Monitor spending habits.',
            'Maintain a positive credit history.',
        ],
        'negative': [
            'Increase income stability.',
            'Reduce outstanding debts.',
            'Improve credit score.',
            'Apply again after improving financial records.',
        ],
    },
    'Diabetes Prediction': {
        'positive': [
            'Reduce sugar and processed food intake.',
            'Exercise at least 30 minutes daily.',
            'Monitor blood glucose levels regularly.',
            'Consult a healthcare professional.',
        ],
        'negative': [
            'Continue a balanced diet.',
            'Maintain healthy body weight.',
            'Exercise regularly.',
            'Schedule routine health checkups.',
        ],
    },
    'Heart Disease Prediction': {
        'positive': [
            'Reduce cholesterol-rich foods.',
            'Control blood pressure regularly.',
            'Avoid smoking and alcohol consumption.',
            'Consult a cardiologist for evaluation.',
        ],
        'negative': [
            'Maintain a heart-healthy diet.',
            'Exercise consistently.',
            'Monitor cholesterol levels annually.',
            'Continue healthy lifestyle habits.',
        ],
    },
    'Student Placement': {
        'positive': [
            'Continue skill development.',
            'Prepare for technical interviews.',
            'Build a strong portfolio and resume.',
            'Participate in coding contests and hackathons.',
        ],
        'negative': [
            'Improve aptitude and reasoning skills.',
            'Practice communication and interview skills.',
            'Complete internships or real-world projects.',
            'Strengthen DSA and programming knowledge.',
        ],
    },
}


def add_recommendations(apps, schema_editor):
    PredictionHistory = apps.get_model('history', 'PredictionHistory')

    for record in PredictionHistory.objects.filter(prediction_type__in=RULES):
        details = dict(record.details or {})
        if details.get('recommendations'):
            continue

        if record.prediction_type == 'Student Placement':
            confidence = details.get('confidence') or []
            probability = confidence[0].get('value') if confidence else None
            positive = probability is not None and float(probability) >= 50
        elif record.prediction_type in {'Loan Approval', 'Credit Card Approval'}:
            positive = record.prediction_result == 'Approved'
        elif record.prediction_type == 'Diabetes Prediction':
            positive = record.prediction_result == 'Diabetic'
        else:
            positive = record.prediction_result == 'Heart Disease Risk'

        details['recommendations'] = RULES[record.prediction_type][
            'positive' if positive else 'negative'
        ]
        record.details = details
        record.save(update_fields=['details'])


class Migration(migrations.Migration):

    dependencies = [
        ('history', '0003_remove_unused_history_detail_sections'),
    ]

    operations = [
        migrations.RunPython(add_recommendations, migrations.RunPython.noop),
    ]
