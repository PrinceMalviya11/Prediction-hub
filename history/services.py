import json
from datetime import timedelta
from functools import lru_cache

import joblib
from django.apps import apps
from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder
from prediction_hub.recommendations import get_recommendations

from .models import PredictionHistory


PREDICTION_CONFIG = {
    'Loan Approval': {
        'model': 'finance.LoanPrediction',
        'model_file': 'loan_model.pkl',
        'data_source': 'loan_approval_dataset.csv',
        'confidence_fields': [
            ('Approval Probability', 'approval_probability', '%'),
            ('Eligibility Score', 'eligibility_score', ' / 100'),
        ],
    },
    'Credit Card Approval': {
        'model': 'finance.CreditCardPrediction',
        'model_file': 'credit_card_model.pkl',
        'data_source': 'Credit Card Approvals.csv',
        'confidence_fields': [
            ('Approval Percentage', 'approval_percentage', '%'),
            ('Credit Risk Score', 'credit_risk_score', '%'),
        ],
    },
    'Diabetes Prediction': {
        'model': 'health.DiabetesPrediction',
        'model_file': 'diabetes_model.pkl',
        'data_source': 'diabetes.csv',
        'confidence_fields': [('Risk Percentage', 'risk_percentage', '%')],
    },
    'Heart Disease Prediction': {
        'model': 'health.HeartDiseasePrediction',
        'model_file': 'heart_model.pkl',
        'data_source': 'Heart_Disease_Prediction.csv',
        'confidence_fields': [('Risk Percentage', 'risk_percentage', '%')],
    },
    'Student Placement': {
        'model': 'education.PlacementPrediction',
        'model_file': 'placement_model.pkl',
        'data_source': 'Placement_Data_Full_Class.csv',
        'confidence_fields': [('Placement Probability', 'placement_probability', '%')],
    },
    'Career Recommendation': {
        'model': 'education.CareerRecommendation',
        'model_file': 'career_model.pkl',
        'data_source': 'career_recommender.csv',
        'career_output': True,
    },
}

OUTPUT_FIELDS = {
    'prediction_result',
    'approval_probability',
    'eligibility_score',
    'recommendation',
    'credit_risk_score',
    'approval_percentage',
    'risk_percentage',
    'health_suggestions',
    'preventive_suggestions',
    'placement_probability',
    'improvement_suggestions',
    'recommended_careers',
}


def _json_safe(value):
    return json.loads(json.dumps(value, cls=DjangoJSONEncoder))


def _display_value(instance, field):
    display_method = getattr(instance, f'get_{field.name}_display', None)
    if display_method:
        return display_method()
    return getattr(instance, field.name)


@lru_cache(maxsize=None)
def _model_name(model_file):
    try:
        pipeline = joblib.load(settings.ML_MODELS_DIR / model_file)
        estimator = (
            pipeline.named_steps.get('classifier')
            if hasattr(pipeline, 'named_steps')
            else pipeline
        )
        name = estimator.__class__.__name__
        return ''.join(f' {char}' if char.isupper() else char for char in name).strip()
    except (FileNotFoundError, KeyError, AttributeError, ValueError):
        return f'Deployed model ({model_file})'


def _inputs_from_instance(instance):
    inputs = []
    for field in instance._meta.fields:
        if (
            field.name in OUTPUT_FIELDS
            or field.name in {'id', 'user', 'created_at'}
            or field.is_relation
        ):
            continue
        inputs.append({
            'name': field.verbose_name.title(),
            'value': _json_safe(_display_value(instance, field)),
            'raw_value': _json_safe(getattr(instance, field.name)),
        })
    return inputs


def build_prediction_details(instance, prediction_type):
    config = PREDICTION_CONFIG[prediction_type]
    confidence = []
    for label, field_name, suffix in config.get('confidence_fields', []):
        value = getattr(instance, field_name)
        confidence.append({
            'name': label,
            'value': value,
            'display_value': f'{value}{suffix}',
        })

    outputs = []
    if config.get('career_output'):
        careers = json.loads(instance.recommended_careers or '[]')
        outputs = [
            {'name': career['name'], 'value': f"{career['match']}% match"}
            for career in careers
        ]

    probability = None
    if prediction_type == 'Student Placement':
        probability = instance.placement_probability
    elif confidence:
        probability = confidence[0]['value']

    return {
        'inputs': _inputs_from_instance(instance),
        'confidence': confidence,
        'recommendations': get_recommendations(
            prediction_type,
            getattr(instance, 'prediction_result', ''),
            probability,
        ),
        'outputs': outputs,
    }


def create_prediction_history(*, instance, module, prediction_type, prediction_result):
    config = PREDICTION_CONFIG[prediction_type]
    details = build_prediction_details(instance, prediction_type)
    model_name = _model_name(config['model_file'])
    data_source = config['data_source']
    details['model_name'] = model_name
    details['file_name'] = data_source
    return PredictionHistory.objects.create(
        user=instance.user,
        module=module,
        prediction_type=prediction_type,
        prediction_result=prediction_result,
        input_summary=str({
            item['name']: item['raw_value']
            for item in details['inputs']
        }),
        source_model=config['model'],
        source_object_id=instance.pk,
        model_name=model_name,
        data_source=data_source,
        details=details,
    )


def get_source_record(history):
    config = PREDICTION_CONFIG.get(history.prediction_type)
    model_label = history.source_model or (config and config['model'])
    if not model_label:
        return None

    try:
        model = apps.get_model(model_label)
    except (LookupError, ValueError):
        return None

    if history.source_object_id:
        return model.objects.filter(
            pk=history.source_object_id,
            user=history.user,
        ).first()

    candidates = model.objects.filter(
        user=history.user,
        created_at__range=(
            history.created_at - timedelta(seconds=10),
            history.created_at + timedelta(seconds=10),
        ),
    )
    return min(
        candidates,
        key=lambda item: abs((item.created_at - history.created_at).total_seconds()),
        default=None,
    )


def get_history_details(history):
    details = history.details.copy() if history.details else {}
    source = get_source_record(history)

    if source and not details:
        details = build_prediction_details(source, history.prediction_type)

    details.setdefault('inputs', [])
    details.setdefault('confidence', [])
    probability = None
    if history.prediction_type == 'Student Placement' and details['confidence']:
        probability = details['confidence'][0].get('value')
    details.setdefault(
        'recommendations',
        get_recommendations(
            history.prediction_type,
            history.prediction_result,
            probability,
        ),
    )
    details.setdefault('outputs', [])
    details['prediction_id'] = source.pk if source else history.source_object_id or history.pk
    return details
