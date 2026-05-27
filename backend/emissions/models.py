from django.db import models

from clients.models import Client
from ingestion.models import IngestionJob, RawRow


class EmissionRecord(models.Model):
	SCOPE_1 = 1
	SCOPE_2 = 2
	SCOPE_3 = 3
	SCOPE_CHOICES = [
		(SCOPE_1, 'Scope 1'),
		(SCOPE_2, 'Scope 2'),
		(SCOPE_3, 'Scope 3'),
	]

	CATEGORY_FUEL = 'fuel'
	CATEGORY_ELECTRICITY = 'electricity'
	CATEGORY_FLIGHT = 'flight'
	CATEGORY_HOTEL = 'hotel'
	CATEGORY_GROUND = 'ground'
	CATEGORY_CHOICES = [
		(CATEGORY_FUEL, 'Fuel'),
		(CATEGORY_ELECTRICITY, 'Electricity'),
		(CATEGORY_FLIGHT, 'Flight'),
		(CATEGORY_HOTEL, 'Hotel'),
		(CATEGORY_GROUND, 'Ground'),
	]

	REVIEW_PENDING = 'pending'
	REVIEW_APPROVED = 'approved'
	REVIEW_REJECTED = 'rejected'
	REVIEW_CHOICES = [
		(REVIEW_PENDING, 'Pending'),
		(REVIEW_APPROVED, 'Approved'),
		(REVIEW_REJECTED, 'Rejected'),
	]

	job = models.ForeignKey(IngestionJob, on_delete=models.CASCADE)
	client = models.ForeignKey(Client, on_delete=models.CASCADE)
	raw_row = models.ForeignKey(RawRow, on_delete=models.PROTECT)
	scope = models.PositiveSmallIntegerField(choices=SCOPE_CHOICES)
	category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
	activity_value = models.DecimalField(max_digits=14, decimal_places=4)
	activity_unit = models.CharField(max_length=50)
	co2e_kg = models.DecimalField(max_digits=16, decimal_places=4)
	period_start = models.DateField(null=True, blank=True)
	period_end = models.DateField(null=True, blank=True)
	source_label = models.CharField(max_length=255, blank=True)
	is_suspicious = models.BooleanField(default=False)
	suspicion_reason = models.TextField(blank=True)
	review_status = models.CharField(
		max_length=20,
		choices=REVIEW_CHOICES,
		default=REVIEW_PENDING,
	)
	reviewed_by = models.CharField(max_length=255, blank=True)
	reviewed_at = models.DateTimeField(null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)
	is_locked = models.BooleanField(default=False)

	def __str__(self) -> str:
		return f"{self.client_id} - {self.category} - {self.co2e_kg}"


class AuditLog(models.Model):
	ACTION_CREATED = 'created'
	ACTION_EDITED = 'edited'
	ACTION_APPROVED = 'approved'
	ACTION_REJECTED = 'rejected'
	ACTION_LOCKED = 'locked'
	ACTION_CHOICES = [
		(ACTION_CREATED, 'Created'),
		(ACTION_EDITED, 'Edited'),
		(ACTION_APPROVED, 'Approved'),
		(ACTION_REJECTED, 'Rejected'),
		(ACTION_LOCKED, 'Locked'),
	]

	record = models.ForeignKey(EmissionRecord, on_delete=models.CASCADE)
	action = models.CharField(max_length=20, choices=ACTION_CHOICES)
	actor = models.CharField(max_length=255)
	timestamp = models.DateTimeField(auto_now_add=True)
	before_json = models.JSONField(null=True, blank=True)
	after_json = models.JSONField(null=True, blank=True)

	def __str__(self) -> str:
		return f"{self.record_id} - {self.action}"
