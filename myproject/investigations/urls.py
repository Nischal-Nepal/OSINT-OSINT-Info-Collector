from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='investigation_dashboard'),
    path('<int:pk>/', views.legacy_investigation_redirect),
    path('<uuid:public_id>/', views.investigation_workspace, name='investigation_workspace'),
    path('<uuid:public_id>/edit/', views.edit_investigation, name='edit_investigation'),
    path('<uuid:public_id>/delete/', views.delete_investigation, name='delete_investigation'),
    path('<uuid:public_id>/checklist/<int:category_id>/', views.checklist_detail, name='checklist_detail'),
    path('<uuid:public_id>/findings/create/', views.create_finding, name='create_finding'),
    path('<uuid:public_id>/findings/<int:finding_id>/edit/', views.edit_finding, name='edit_finding'),
    path('<uuid:public_id>/evidence/create/', views.create_evidence, name='create_evidence'),
    path('<uuid:public_id>/reports/create/', views.create_report, name='create_report'),
    path('<uuid:public_id>/reports/<int:report_id>/download/', views.download_report, name='download_report'),
]
