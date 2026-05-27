from django.db import models

from clients.models import Client


class IngestionJob(models.Model):
	SOURCE_SAP = 'sap'
	SOURCE_UTILITY = 'utility'
	SOURCE_TRAVEL = 'travel'
	SOURCE_CHOICES = [
		(SOURCE_SAP, 'SAP'),
		(SOURCE_UTILITY, 'Utility'),
		(SOURCE_TRAVEL, 'Travel'),
	]

	STATUS_PENDING = 'pending'
	STATUS_PROCESSING = 'processing'
	STATUS_DONE = 'done'
	STATUS_FAILED = 'failed'
	STATUS_CHOICES = [
		(STATUS_PENDING, 'Pending'),
		(STATUS_PROCESSING, 'Processing'),
		(STATUS_DONE, 'Done'),
		(STATUS_FAILED, 'Failed'),
	]

	client = models.ForeignKey(Client, on_delete=models.CASCADE)
	source_type = models.CharField(max_length=20, choices=SOURCE_CHOICES)
	filename = models.CharField(max_length=255)
	uploaded_at = models.DateTimeField(auto_now_add=True)
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
	row_count = models.PositiveIntegerField(default=0)
	error_count = models.PositiveIntegerField(default=0)

	def __str__(self) -> str:
		return f"{self.client.name} - {self.source_type} - {self.filename}"


class RawRow(models.Model):
	STATUS_OK = 'ok'
	STATUS_ERROR = 'error'
	STATUS_CHOICES = [
		(STATUS_OK, 'OK'),
		(STATUS_ERROR, 'Error'),
	]

	job = models.ForeignKey(IngestionJob, on_delete=models.CASCADE)
	raw_json = models.JSONField()
	row_number = models.PositiveIntegerField()
	parse_status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_OK)
	error_message = models.TextField(blank=True)

	class Meta:
		unique_together = ('job', 'row_number')

	def __str__(self) -> str:
		return f"{self.job_id} - {self.row_number}"
