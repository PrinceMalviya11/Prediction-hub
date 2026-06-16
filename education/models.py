from django.db import models
from django.contrib.auth.models import User


class PlacementPrediction(models.Model):
    WORK_EXP_CHOICES = [(0, 'No'), (1, 'Yes')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='placement_predictions')
    ssc_percentage = models.FloatField()
    hsc_percentage = models.FloatField()
    degree_percentage = models.FloatField()
    work_experience = models.IntegerField(choices=WORK_EXP_CHOICES)
    aptitude_score = models.FloatField()
    communication_skills = models.IntegerField()

    # Results
    prediction_result = models.CharField(max_length=20)
    placement_probability = models.FloatField(default=0)
    improvement_suggestions = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Placement Prediction #{self.pk} - {self.prediction_result}"


class CareerRecommendation(models.Model):
    DOMAIN_CHOICES = [
        (0, 'Web Development'), (1, 'Data Science'),
        (2, 'Cybersecurity'), (3, 'Cloud Computing'),
        (4, 'Design')
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='career_recommendations')
    coding_skills = models.IntegerField()
    analytical_skills = models.IntegerField()
    communication_skills = models.IntegerField()
    creativity_skills = models.IntegerField()
    programming_knowledge = models.IntegerField()
    math_skills = models.IntegerField()
    domain_interest = models.IntegerField(choices=DOMAIN_CHOICES)
    academic_performance = models.FloatField()

    # Results
    recommended_careers = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Career Recommendation #{self.pk}"
