from django.urls import path
from . import views

app_name = 'health'

urlpatterns = [
    path('diabetes/', views.diabetes_prediction_view, name='diabetes_prediction'),
    path('diabetes/result/<int:pk>/', views.diabetes_result_view, name='diabetes_result'),
    path('heart/', views.heart_prediction_view, name='heart_prediction'),
    path('heart/result/<int:pk>/', views.heart_result_view, name='heart_result'),
]
