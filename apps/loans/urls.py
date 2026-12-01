from django.urls import path
from . import views

app_name = 'loans'

urlpatterns = [
    path('secretary/', views.secretary_portal_view, name='secretary_portal'),
    path('applications/', views.loan_applications_view, name='applications'),
    path('members/', views.members_directory_view, name='members_directory'),
]
