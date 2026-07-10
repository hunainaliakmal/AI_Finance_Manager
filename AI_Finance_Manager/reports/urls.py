from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('trial-balance/pdf/', views.trial_balance_pdf, name='trial_balance_pdf'),
    path('trial-balance/excel/', views.trial_balance_excel, name='trial_balance_excel'),
]
