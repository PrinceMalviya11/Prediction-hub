from django.contrib import admin
from .models import PredictionHistory


@admin.register(PredictionHistory)
class PredictionHistoryAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'user', 'module', 'prediction_type',
        'prediction_result', 'model_name', 'created_at',
    )
    list_filter = ('module', 'prediction_type', 'created_at')
    search_fields = ('user__username', 'prediction_type', 'prediction_result')
    readonly_fields = ('created_at',)
