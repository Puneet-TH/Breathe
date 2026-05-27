from django.urls import path

from .views import EmissionRecordListView, EmissionSummaryView, ReviewEmissionRecordView

urlpatterns = [
    path('', EmissionRecordListView.as_view(), name='emissions-list'),
    path('summary/', EmissionSummaryView.as_view(), name='emissions-summary'),
    path('<int:pk>/review/', ReviewEmissionRecordView.as_view(), name='emissions-review'),
]
