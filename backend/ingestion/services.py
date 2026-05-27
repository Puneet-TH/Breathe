import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from io import StringIO

from django.db import transaction
from django.utils import timezone

from emissions.models import AuditLog, EmissionRecord
from .models import IngestionJob, RawRow
from .parsers import parse_sap_rows, parse_travel_rows, parse_utility_rows


def _to_decimal(value):
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError):
        return None


def _apply_suspicion_rules(parsed_rows):
    values_by_category = {}
    for parsed in parsed_rows:
        emission = parsed.get('emission')
        if not emission:
            continue
        value = _to_decimal(emission.get('activity_value'))
        if value is None:
            continue
        values_by_category.setdefault(emission['category'], []).append(value)

    averages = {}
    for category, values in values_by_category.items():
        if values:
            averages[category] = sum(values) / Decimal(len(values))

    today = timezone.localdate()
    for parsed in parsed_rows:
        emission = parsed.get('emission')
        if not emission:
            continue
        reasons = []
        value = _to_decimal(emission.get('activity_value'))
        if value is None:
            reasons.append('Activity value is missing or invalid')
        else:
            if value <= 0:
                reasons.append('Activity value is zero or negative')
            avg = averages.get(emission['category'])
            if avg and value > avg * 3:
                reasons.append('Activity value is over 3x the job average')

        if parsed.get('unit_unknown'):
            reasons.append('Unit could not be normalized')

        period_start = emission.get('period_start')
        period_end = emission.get('period_end')
        if isinstance(period_start, date) and period_start > today:
            reasons.append('Period start is in the future')
        if isinstance(period_start, date) and isinstance(period_end, date):
            if period_end < period_start:
                reasons.append('Period end is before period start')

        emission['is_suspicious'] = bool(reasons)
        emission['suspicion_reason'] = '; '.join(reasons)


def process_upload(job: IngestionJob, file_obj):
    job.status = IngestionJob.STATUS_PROCESSING
    job.save(update_fields=['status'])
    try:
        content = file_obj.read().decode('utf-8-sig')
        reader = csv.DictReader(StringIO(content))
        rows = list(reader)
        job.row_count = len(rows)

        if job.source_type == IngestionJob.SOURCE_SAP:
            parsed_rows = parse_sap_rows(rows)
        elif job.source_type == IngestionJob.SOURCE_UTILITY:
            parsed_rows = parse_utility_rows(rows)
        elif job.source_type == IngestionJob.SOURCE_TRAVEL:
            parsed_rows = parse_travel_rows(rows)
        else:
            raise ValueError('Unsupported source type')

        _apply_suspicion_rules(parsed_rows)

        error_count = 0
        with transaction.atomic():
            for index, parsed in enumerate(parsed_rows, start=1):
                raw_row = RawRow.objects.create(
                    job=job,
                    raw_json=parsed['raw_json'],
                    row_number=index,
                    parse_status=parsed['parse_status'],
                    error_message=parsed.get('error_message', ''),
                )
                if parsed['parse_status'] == RawRow.STATUS_ERROR or not parsed.get('emission'):
                    error_count += 1
                    continue

                emission = parsed['emission']
                record = EmissionRecord.objects.create(
                    job=job,
                    client=job.client,
                    raw_row=raw_row,
                    scope=emission['scope'],
                    category=emission['category'],
                    activity_value=emission['activity_value'],
                    activity_unit=emission['activity_unit'],
                    co2e_kg=emission['co2e_kg'],
                    period_start=emission.get('period_start'),
                    period_end=emission.get('period_end'),
                    source_label=emission.get('source_label', ''),
                    is_suspicious=emission.get('is_suspicious', False),
                    suspicion_reason=emission.get('suspicion_reason', ''),
                )
                AuditLog.objects.create(
                    record=record,
                    action=AuditLog.ACTION_CREATED,
                    actor='system',
                    after_json={
                        'scope': record.scope,
                        'category': record.category,
                        'activity_value': str(record.activity_value),
                        'activity_unit': record.activity_unit,
                        'co2e_kg': str(record.co2e_kg),
                        'period_start': record.period_start.isoformat() if record.period_start else None,
                        'period_end': record.period_end.isoformat() if record.period_end else None,
                        'source_label': record.source_label,
                        'is_suspicious': record.is_suspicious,
                        'suspicion_reason': record.suspicion_reason,
                        'review_status': record.review_status,
                        'is_locked': record.is_locked,
                    },
                )

        job.error_count = error_count
        job.status = IngestionJob.STATUS_DONE
        job.save(update_fields=['row_count', 'error_count', 'status'])
        return job
    except Exception:
        job.status = IngestionJob.STATUS_FAILED
        job.error_count = job.row_count
        job.save(update_fields=['error_count', 'status'])
        raise
