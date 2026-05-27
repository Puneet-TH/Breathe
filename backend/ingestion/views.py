from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from clients.models import Client
from .models import IngestionJob, RawRow
from .serializers import (
	IngestionJobDetailSerializer,
	IngestionJobSerializer,
	UploadSerializer,
)
from .services import process_upload


class UploadView(APIView):
	def post(self, request):
		serializer = UploadSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		client = get_object_or_404(Client, id=serializer.validated_data['client_id'])
		source_type = serializer.validated_data['source_type']
		upload_file = serializer.validated_data['file']

		job = IngestionJob.objects.create(
			client=client,
			source_type=source_type,
			filename=upload_file.name,
			status=IngestionJob.STATUS_PENDING,
		)

		process_upload(job, upload_file)
		return Response(IngestionJobSerializer(job).data, status=status.HTTP_201_CREATED)


class IngestionJobListView(generics.ListAPIView):
	serializer_class = IngestionJobSerializer

	def get_queryset(self):
		queryset = IngestionJob.objects.all().order_by('-uploaded_at')
		client_id = self.request.query_params.get('client_id')
		if client_id:
			queryset = queryset.filter(client_id=client_id)
		return queryset


class IngestionJobDetailView(generics.RetrieveAPIView):
	serializer_class = IngestionJobDetailSerializer
	queryset = IngestionJob.objects.all()

	def get_serializer_context(self):
		context = super().get_serializer_context()
		include_all = self.request.query_params.get('include_all', 'false').lower() == 'true'
		if include_all:
			context['raw_rows_queryset'] = RawRow.objects.filter(job_id=self.kwargs['pk'])
		else:
			context['raw_rows_queryset'] = RawRow.objects.filter(
				job_id=self.kwargs['pk'], parse_status=RawRow.STATUS_ERROR
			)
		return context
