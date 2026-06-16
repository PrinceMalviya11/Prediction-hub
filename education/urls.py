from django.urls import path
from . import views

app_name = 'education'

urlpatterns = [
    path('placement/', views.placement_prediction_view, name='placement_prediction'),
    path('placement/result/<int:pk>/', views.placement_result_view, name='placement_result'),
    path('career/', views.career_recommendation_view, name='career_recommendation'),
    path('career/result/<int:pk>/', views.career_result_view, name='career_result'),
]
