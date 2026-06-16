from django.urls import path
from . import views

app_name = 'history'

urlpatterns = [
    path('', views.history_list_view, name='history_list'),
    path('<int:pk>/', views.history_detail_view, name='history_detail'),
    path('<int:pk>/report/', views.history_report_view, name='history_report'),
    path('delete/<int:pk>/', views.history_delete_view, name='history_delete'),
]
