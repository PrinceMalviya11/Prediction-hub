from django.db import models
from django.contrib.auth.models import User


class PredictionHistory(models.Model):
    MODULE_CHOICES = [
        ('Finance', 'Finance'),
        ('Health', 'Health'),
        ('Education', 'Education'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='prediction_history')
    module = models.CharField(max_length=20, choices=MODULE_CHOICES)
    prediction_type = models.CharField(max_length=50)
    prediction_result = models.CharField(max_length=50)
    input_summary = models.TextField(blank=True)
    source_model = models.CharField(max_length=100, blank=True)
    source_object_id = models.PositiveBigIntegerField(null=True, blank=True)
    model_name = models.CharField(max_length=150, blank=True)
    data_source = models.CharField(max_length=255, blank=True)
    uploaded_file_info = models.CharField(max_length=255, blank=True)
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Prediction Histories'

    def __str__(self):
        return f"{self.prediction_type} - {self.prediction_result} ({self.created_at:%Y-%m-%d})"
