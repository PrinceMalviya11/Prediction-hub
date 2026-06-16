from django.urls import path
from . import views

app_name = 'finance'

urlpatterns = [
    path('loan/', views.loan_prediction_view, name='loan_prediction'),
    path('loan/result/<int:pk>/', views.loan_result_view, name='loan_result'),
    path('credit-card/', views.credit_card_prediction_view, name='credit_card_prediction'),
    path('credit-card/result/<int:pk>/', views.credit_card_result_view, name='credit_card_result'),
]
