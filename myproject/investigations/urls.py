from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='investigation_dashboard'),
    path('create/', views.create_investigation, name='create_investigation'),
    path('<int:pk>/', views.investigation_workspace, name='investigation_workspace'),
    path('<int:pk>/edit/', views.edit_investigation, name='edit_investigation'),
    path('<int:pk>/delete/', views.delete_investigation, name='delete_investigation'),
    path('<int:pk>/checklist/<int:category_id>/', views.checklist_detail, name='checklist_detail'),
    path('<int:pk>/findings/create/', views.create_finding, name='create_finding'),
    path('<int:pk>/findings/<int:finding_id>/edit/', views.edit_finding, name='edit_finding'),
    path('<int:pk>/evidence/create/', views.create_evidence, name='create_evidence'),
    path('<int:pk>/reports/create/', views.create_report, name='create_report'),
    path('<int:pk>/reports/<int:report_id>/download/', views.download_report, name='download_report'),
]
