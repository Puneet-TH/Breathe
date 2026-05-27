from decimal import Decimal


def record_snapshot(record):
    return {
        'scope': record.scope,
        'category': record.category,
        'activity_value': str(Decimal(record.activity_value)),
        'activity_unit': record.activity_unit,
        'co2e_kg': str(Decimal(record.co2e_kg)),
        'period_start': record.period_start.isoformat() if record.period_start else None,
        'period_end': record.period_end.isoformat() if record.period_end else None,
        'source_label': record.source_label,
        'is_suspicious': record.is_suspicious,
        'suspicion_reason': record.suspicion_reason,
        'review_status': record.review_status,
        'reviewed_by': record.reviewed_by,
        'reviewed_at': record.reviewed_at.isoformat() if record.reviewed_at else None,
        'is_locked': record.is_locked,
    }
