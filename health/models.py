from django.db import models
from django.contrib.auth.models import User


class DiabetesPrediction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='diabetes_predictions')
    pregnancies = models.IntegerField()
    glucose = models.FloatField()
    blood_pressure = models.FloatField()
    skin_thickness = models.FloatField()
    insulin = models.FloatField()
    bmi = models.FloatField()
    diabetes_pedigree = models.FloatField()
    age = models.IntegerField()

    # Results
    prediction_result = models.CharField(max_length=20)
    risk_percentage = models.FloatField(default=0)
    health_suggestions = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Diabetes Prediction #{self.pk} - {self.prediction_result}"


class HeartDiseasePrediction(models.Model):
    SEX_CHOICES = [(0, 'Female'), (1, 'Male')]
    CHEST_PAIN_CHOICES = [
        (0, 'Typical Angina'), (1, 'Atypical Angina'),
        (2, 'Non-anginal Pain'), (3, 'Asymptomatic')
    ]
    ECG_CHOICES = [
        (0, 'Normal'), (1, 'ST-T Wave Abnormality'),
        (2, 'Left Ventricular Hypertrophy')
    ]
    ANGINA_CHOICES = [(0, 'No'), (1, 'Yes')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='heart_predictions')
    age = models.IntegerField()
    sex = models.IntegerField(choices=SEX_CHOICES)
    chest_pain_type = models.IntegerField(choices=CHEST_PAIN_CHOICES)
    resting_bp = models.FloatField()
    cholesterol = models.FloatField()
    fasting_bs = models.IntegerField(choices=[(0, 'No (< 120 mg/dl)'), (1, 'Yes (> 120 mg/dl)')])
    ecg_results = models.IntegerField(choices=ECG_CHOICES)
    max_hr = models.FloatField()
    exercise_angina = models.IntegerField(choices=ANGINA_CHOICES)

    # Results
    prediction_result = models.CharField(max_length=30)
    risk_percentage = models.FloatField(default=0)
    preventive_suggestions = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Heart Disease Prediction #{self.pk} - {self.prediction_result}"
