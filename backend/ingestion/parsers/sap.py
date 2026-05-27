from datetime import datetime
from decimal import Decimal, InvalidOperation

from ..constants import EMISSION_FACTORS
from emissions.models import EmissionRecord
from ingestion.models import RawRow


_UNIT_ALIASES = {
    'l': 'liters',
    'liter': 'liters',
    'liters': 'liters',
    'ltr': 'liters',
    'gallon': 'gallons',
    'gallons': 'gallons',
    'gal': 'gallons',
    'kg': 'kg',
    'kilogram': 'kg',
    'kilograms': 'kg',
    't': 'tonnes',
    'tonne': 'tonnes',
    'tonnes': 'tonnes',
}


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
    for fmt in ('%d.%m.%Y', '%Y-%m-%d'):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def parse_sap_rows(rows):
    parsed = []
    for row in rows:
        raw_json = row
        quantity = _parse_decimal(row.get('Menge') or row.get('quantity'))
        unit_raw = (row.get('Einheit') or row.get('unit') or '').strip()
        unit_key = _UNIT_ALIASES.get(unit_raw.lower(), '')
        fuel_type = (row.get('Kraftstofftyp') or row.get('fuel_type') or 'diesel').lower()
        plant_code = row.get('Werk') or row.get('plant_code') or ''
        date_value = _parse_date(row.get('Buchungsdatum') or row.get('booking_date'))

        if quantity is None or not unit_raw:
            parsed.append(
                {
                    'raw_json': raw_json,
                    'parse_status': RawRow.STATUS_ERROR,
                    'error_message': 'Missing quantity or unit',
                }
            )
            continue

        unit_unknown = False
        activity_value = quantity
        activity_unit = unit_raw

        if unit_key == 'liters':
            activity_unit = 'liters'
        elif unit_key == 'gallons':
            activity_value = quantity * Decimal('3.78541')
            activity_unit = 'liters'
        elif unit_key == 'kg':
            activity_unit = 'kg'
            unit_unknown = True
        elif unit_key == 'tonnes':
            activity_value = quantity * Decimal('1000')
            activity_unit = 'kg'
            unit_unknown = True
        else:
            unit_unknown = True

        if 'petrol' in fuel_type or 'gas' in fuel_type:
            factor = Decimal(str(EMISSION_FACTORS['petrol_liters']))
        else:
            factor = Decimal(str(EMISSION_FACTORS['diesel_liters']))

        co2e_kg = activity_value * factor if activity_unit == 'liters' else Decimal('0')

        parsed.append(
            {
                'raw_json': raw_json,
                'parse_status': RawRow.STATUS_OK,
                'unit_unknown': unit_unknown,
                'emission': {
                    'scope': EmissionRecord.SCOPE_1,
                    'category': EmissionRecord.CATEGORY_FUEL,
                    'activity_value': activity_value,
                    'activity_unit': activity_unit,
                    'co2e_kg': co2e_kg,
                    'period_start': date_value,
                    'period_end': date_value,
                    'source_label': plant_code,
                },
            }
        )

    return parsed
