from django.urls import path
from .views import DashboardView, DailyLogCreateView, DailyLogUpdateView

app_name = 'tracker'

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path('logs/new/', DailyLogCreateView.as_view(), name='log_create'),
    path('logs/<int:pk>/edit/', DailyLogUpdateView.as_view(), name='log_edit'),
]
