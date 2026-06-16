from django.db import models
from django.contrib.auth.models import User


class LoanPrediction(models.Model):
    GENDER_CHOICES = [(0, 'Female'), (1, 'Male')]
    MARRIED_CHOICES = [(0, 'No'), (1, 'Yes')]
    EDUCATION_CHOICES = [(0, 'Not Graduate'), (1, 'Graduate')]
    SELF_EMPLOYED_CHOICES = [(0, 'No'), (1, 'Yes')]
    PROPERTY_AREA_CHOICES = [(0, 'Rural'), (1, 'Semiurban'), (2, 'Urban')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='loan_predictions')
    gender = models.IntegerField(choices=GENDER_CHOICES)
    married = models.IntegerField(choices=MARRIED_CHOICES)
    dependents = models.IntegerField()
    education = models.IntegerField(choices=EDUCATION_CHOICES)
    self_employed = models.IntegerField(choices=SELF_EMPLOYED_CHOICES)
    applicant_income = models.FloatField()
    coapplicant_income = models.FloatField()
    loan_amount = models.FloatField()
    loan_term = models.FloatField()
    credit_history = models.IntegerField()
    property_area = models.IntegerField(choices=PROPERTY_AREA_CHOICES)

    # Results
    prediction_result = models.CharField(max_length=20)
    approval_probability = models.FloatField(default=0)
    eligibility_score = models.FloatField(default=0)
    recommendation = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Loan Prediction #{self.pk} - {self.prediction_result}"


class CreditCardPrediction(models.Model):
    EMPLOYMENT_CHOICES = [
        (0, 'Unemployed'), (1, 'Part-time'),
        (2, 'Full-time'), (3, 'Self-employed')
    ]
    FAMILY_CHOICES = [(0, 'Single'), (1, 'Married'), (2, 'Divorced')]
    HOUSING_CHOICES = [(0, 'Rented'), (1, 'Owned'), (2, 'With Parents')]
    EDUCATION_CHOICES = [
        (0, 'High School'), (1, 'Bachelor'),
        (2, 'Master'), (3, 'PhD')
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='credit_card_predictions')
    age = models.IntegerField()
    annual_income = models.FloatField()
    employment_status = models.IntegerField(choices=EMPLOYMENT_CHOICES)
    family_status = models.IntegerField(choices=FAMILY_CHOICES)
    housing_type = models.IntegerField(choices=HOUSING_CHOICES)
    education_level = models.IntegerField(choices=EDUCATION_CHOICES)
    existing_credit = models.IntegerField()

    # Results
    prediction_result = models.CharField(max_length=20)
    credit_risk_score = models.FloatField(default=0)
    approval_percentage = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Credit Card Prediction #{self.pk} - {self.prediction_result}"
