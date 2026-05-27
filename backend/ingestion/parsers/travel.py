import math
from datetime import datetime
from decimal import Decimal, InvalidOperation

from ..constants import EMISSION_FACTORS
from emissions.models import EmissionRecord
from ingestion.models import RawRow


_AIRPORTS = {
    'DEL': (28.5562, 77.1000),
    'BOM': (19.0896, 72.8656),
    'BLR': (13.1986, 77.7066),
    'LHR': (51.4700, -0.4543),
    'CDG': (49.0097, 2.5479),
    'JFK': (40.6413, -73.7781),
    'SFO': (37.6213, -122.3790),
    'SIN': (1.3644, 103.9915),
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
    for fmt in ('%Y-%m-%d', '%d/%m/%Y'):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def _haversine_km(origin, destination):
    lat1, lon1 = origin
    lat2, lon2 = destination
    radius = 6371
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = math.sin(delta_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    return Decimal(str(2 * radius * math.atan2(math.sqrt(a), math.sqrt(1 - a))))


def parse_travel_rows(rows):
    parsed = []
    for row in rows:
        raw_json = row
        trip_type = (row.get('trip_type') or '').lower().strip()
        employee_id = row.get('employee_id') or ''
        period_start = _parse_date(row.get('start_date') or row.get('date'))
        period_end = _parse_date(row.get('end_date')) or period_start
        unit_unknown = False

        if trip_type == 'flight':
            origin = (row.get('origin') or row.get('from') or '').upper()
            destination = (row.get('destination') or row.get('to') or '').upper()
            if origin not in _AIRPORTS or destination not in _AIRPORTS:
                parsed.append(
                    {
                        'raw_json': raw_json,
                        'parse_status': RawRow.STATUS_ERROR,
                        'error_message': 'Unknown airport code',
                    }
                )
                continue
            distance = _haversine_km(_AIRPORTS[origin], _AIRPORTS[destination])
            co2e_kg = distance * Decimal(str(EMISSION_FACTORS['flight_km_economy']))
            emission = {
                'scope': EmissionRecord.SCOPE_3,
                'category': EmissionRecord.CATEGORY_FLIGHT,
                'activity_value': distance,
                'activity_unit': 'km',
                'co2e_kg': co2e_kg,
                'period_start': period_start,
                'period_end': period_end,
                'source_label': employee_id,
            }
        elif trip_type == 'hotel':
            nights = _parse_decimal(row.get('nights') or row.get('night_count'))
            if nights is None:
                parsed.append(
                    {
                        'raw_json': raw_json,
                        'parse_status': RawRow.STATUS_ERROR,
                        'error_message': 'Missing hotel nights',
                    }
                )
                continue
            co2e_kg = nights * Decimal(str(EMISSION_FACTORS['hotel_night']))
            emission = {
                'scope': EmissionRecord.SCOPE_3,
                'category': EmissionRecord.CATEGORY_HOTEL,
                'activity_value': nights,
                'activity_unit': 'nights',
                'co2e_kg': co2e_kg,
                'period_start': period_start,
                'period_end': period_end,
                'source_label': row.get('city') or employee_id,
            }
        elif trip_type in ['car', 'rail', 'ground']:
            cost = _parse_decimal(row.get('cost_usd') or row.get('amount_usd') or row.get('cost'))
            if cost is None:
                parsed.append(
                    {
                        'raw_json': raw_json,
                        'parse_status': RawRow.STATUS_ERROR,
                        'error_message': 'Missing ground transport cost',
                    }
                )
                continue
            distance = cost / Decimal('0.50')
            unit_unknown = True
            co2e_kg = distance * Decimal(str(EMISSION_FACTORS['car_km']))
            emission = {
                'scope': EmissionRecord.SCOPE_3,
                'category': EmissionRecord.CATEGORY_GROUND,
                'activity_value': distance,
                'activity_unit': 'km',
                'co2e_kg': co2e_kg,
                'period_start': period_start,
                'period_end': period_end,
                'source_label': employee_id,
            }
        else:
            parsed.append(
                {
                    'raw_json': raw_json,
                    'parse_status': RawRow.STATUS_ERROR,
                    'error_message': 'Unknown trip type',
                }
            )
            continue

        parsed.append(
            {
                'raw_json': raw_json,
                'parse_status': RawRow.STATUS_OK,
                'unit_unknown': unit_unknown,
                'emission': emission,
            }
        )

    return parsed
