from django.urls import path

from .views import IngestionJobDetailView, IngestionJobListView, UploadView

urlpatterns = [
    path('upload/', UploadView.as_view(), name='ingest-upload'),
    path('jobs/', IngestionJobListView.as_view(), name='ingest-jobs'),
    path('jobs/<int:pk>/', IngestionJobDetailView.as_view(), name='ingest-job-detail'),
]
