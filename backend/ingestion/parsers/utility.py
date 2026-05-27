from datetime import datetime
from decimal import Decimal, InvalidOperation

from ..constants import EMISSION_FACTORS
from emissions.models import EmissionRecord
from ingestion.models import RawRow


def _parse_decimal(value):
    if value is None or value == '':
        return None
    try:
        return Decimal(str(value).replace(',', '.'))
    except InvalidOperation:
        return None


def _parse_date(value):
    if not value:
        return None
    for fmt in ('%d-%b-%Y', '%Y-%m-%d', '%d/%m/%Y'):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def _parse_period(row):
    start = _parse_date(row.get('period_start') or row.get('start_date'))
    end = _parse_date(row.get('period_end') or row.get('end_date'))
    period = row.get('billing_period') or row.get('period') or ''
    if start and end:
        return start, end
    if 'to' in period:
        left, right = period.split('to', 1)
        return _parse_date(left.strip()), _parse_date(right.strip())
    return start, end


def parse_utility_rows(rows):
    parsed = []
    for row in rows:
        raw_json = row
        quantity = _parse_decimal(row.get('quantity') or row.get('usage') or row.get('consumption'))
        unit_raw = (row.get('unit') or row.get('units') or '').strip().lower()
        meter_id = row.get('meter_id') or row.get('meter') or ''
        site = row.get('site') or row.get('building') or ''
        period_start, period_end = _parse_period(row)

        if quantity is None or not unit_raw:
            parsed.append(
                {
                    'raw_json': raw_json,
                    'parse_status': RawRow.STATUS_ERROR,
                    'error_message': 'Missing usage or unit',
                }
            )
            continue

        unit_unknown = False
        activity_value = quantity
        if unit_raw in ['mwh', 'mwhr']:
            activity_value = quantity * Decimal('1000')
        elif unit_raw in ['kwh', 'kwhr', 'units']:
            if unit_raw == 'units':
                unit_unknown = True
        else:
            unit_unknown = True

        co2e_kg = activity_value * Decimal(str(EMISSION_FACTORS['electricity_kwh']))

        parsed.append(
            {
                'raw_json': raw_json,
                'parse_status': RawRow.STATUS_OK,
                'unit_unknown': unit_unknown,
                'emission': {
                    'scope': EmissionRecord.SCOPE_2,
                    'category': EmissionRecord.CATEGORY_ELECTRICITY,
                    'activity_value': activity_value,
                    'activity_unit': 'kWh',
                    'co2e_kg': co2e_kg,
                    'period_start': period_start,
                    'period_end': period_end,
                    'source_label': meter_id or site,
                },
            }
        )

    return parsed
