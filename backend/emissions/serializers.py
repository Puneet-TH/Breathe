from rest_framework import serializers

from .models import AuditLog, EmissionRecord


class EmissionRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmissionRecord
        fields = [
            'id',
            'job',
            'client',
            'raw_row',
            'scope',
            'category',
            'activity_value',
            'activity_unit',
            'co2e_kg',
            'period_start',
            'period_end',
            'source_label',
            'is_suspicious',
            'suspicion_reason',
            'review_status',
            'reviewed_by',
            'reviewed_at',
            'created_at',
            'updated_at',
            'is_locked',
        ]


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = ['id', 'record', 'action', 'actor', 'timestamp', 'before_json', 'after_json']


class ReviewSerializer(serializers.Serializer):
    review_status = serializers.ChoiceField(choices=EmissionRecord.REVIEW_CHOICES)
    reviewed_by = serializers.CharField(max_length=255, required=False, allow_blank=True)
