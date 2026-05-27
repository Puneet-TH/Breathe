from rest_framework import serializers

from .models import IngestionJob, RawRow


class IngestionJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = IngestionJob
        fields = [
            'id',
            'client',
            'source_type',
            'filename',
            'uploaded_at',
            'status',
            'row_count',
            'error_count',
        ]


class RawRowSerializer(serializers.ModelSerializer):
    class Meta:
        model = RawRow
        fields = ['id', 'job', 'raw_json', 'row_number', 'parse_status', 'error_message']


class IngestionJobDetailSerializer(IngestionJobSerializer):
    raw_rows = serializers.SerializerMethodField()

    class Meta(IngestionJobSerializer.Meta):
        fields = IngestionJobSerializer.Meta.fields + ['raw_rows']

    def get_raw_rows(self, obj):
        queryset = self.context.get('raw_rows_queryset')
        if queryset is None:
            queryset = obj.rawrow_set.all()
        return RawRowSerializer(queryset, many=True).data


class UploadSerializer(serializers.Serializer):
    client_id = serializers.IntegerField()
    source_type = serializers.ChoiceField(choices=IngestionJob.SOURCE_CHOICES)
    file = serializers.FileField()
