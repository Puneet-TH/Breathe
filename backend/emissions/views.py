from decimal import Decimal

from django.db.models import Sum
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AuditLog, EmissionRecord
from .serializers import EmissionRecordSerializer, ReviewSerializer
from .utils import record_snapshot


class EmissionRecordListView(generics.ListAPIView):
	serializer_class = EmissionRecordSerializer

	def get_queryset(self):
		queryset = EmissionRecord.objects.all().order_by('-created_at')
		filters = {
			'scope': self.request.query_params.get('scope'),
			'review_status': self.request.query_params.get('review_status'),
			'category': self.request.query_params.get('category'),
			'client_id': self.request.query_params.get('client_id'),
			'job_id': self.request.query_params.get('job_id'),
		}
		for field, value in filters.items():
			if value:
				queryset = queryset.filter(**{field: value})
		return queryset


class ReviewEmissionRecordView(APIView):
	def patch(self, request, pk):
		record = EmissionRecord.objects.get(pk=pk)
		serializer = ReviewSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		before = record_snapshot(record)

		review_status = serializer.validated_data['review_status']
		reviewed_by = serializer.validated_data.get('reviewed_by', '')
		record.review_status = review_status
		record.reviewed_by = reviewed_by
		record.reviewed_at = timezone.now()
		if review_status == EmissionRecord.REVIEW_APPROVED:
			record.is_locked = True
		record.save()

		AuditLog.objects.create(
			record=record,
			action=(
				AuditLog.ACTION_APPROVED
				if review_status == EmissionRecord.REVIEW_APPROVED
				else AuditLog.ACTION_REJECTED
			),
			actor=reviewed_by or 'analyst',
			before_json=before,
			after_json=record_snapshot(record),
		)
		return Response(EmissionRecordSerializer(record).data, status=status.HTTP_200_OK)


class EmissionSummaryView(APIView):
	def get(self, request):
		queryset = EmissionRecord.objects.all()
		client_id = request.query_params.get('client_id')
		if client_id:
			queryset = queryset.filter(client_id=client_id)

		totals = (
			queryset.values('scope')
			.annotate(total=Sum('co2e_kg'))
			.order_by('scope')
		)
		totals_by_scope = {item['scope']: item['total'] or Decimal('0') for item in totals}
		data = {
			'scope_1_total': str(totals_by_scope.get(EmissionRecord.SCOPE_1, Decimal('0'))),
			'scope_2_total': str(totals_by_scope.get(EmissionRecord.SCOPE_2, Decimal('0'))),
			'scope_3_total': str(totals_by_scope.get(EmissionRecord.SCOPE_3, Decimal('0'))),
			'flagged_count': queryset.filter(is_suspicious=True).count(),
		}
		return Response(data, status=status.HTTP_200_OK)
