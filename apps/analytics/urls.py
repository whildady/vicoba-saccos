from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('risk/', views.risk_assessment_view, name='risk_assessment'),
    path('reports/', views.reports_view, name='reports'),
    path('system-admin/', views.system_admin_view, name='system_admin'),
    path('export-excel/', views.export_members_excel_view, name='export_excel'),
    path('global-search/', views.global_search_view, name='global_search'),
    path('about/', views.about_view, name='about'),
    path('rules/', views.rules_view, name='rules'),
    path('support/', views.support_view, name='support'),
]
