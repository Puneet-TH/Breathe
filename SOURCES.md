# SOURCES

## SAP Fuel Export
- Researched: Common SAP CSV exports for material movement and fuel usage (SE16N/SQVI style CSV outputs).
- Learned: Fields are often localized and include plant codes, quantities, and units.
- Sample Data: Uses German headers, DD.MM.YYYY dates, mixed units, and plant codes without descriptions.
- What Breaks: Real exports can include multiple line item types and require material master data joins.

## Utility Electricity
- Researched: Utility portals typically offer CSV exports with billing period ranges and meter identifiers.
- Learned: Billing periods do not align to calendar months; units can be kWh, MWh, or "units".
- Sample Data: Includes multiple meters per site, overlapping billing periods, and mixed units.
- What Breaks: Some portals only provide PDF or split usage into peak/off-peak slabs.

## Corporate Travel (Concur CSV)
- Researched: Typical Concur export fields like trip type, origin/destination airport codes, cost, and employee ID.
- Learned: Flight rows rarely include distance; hotel rows often only include city and nights; ground transport often only has cost.
- Sample Data: Mixes flight/hotel/ground rows with airport codes, missing values, and employee IDs.
- What Breaks: Airport codes not in the lookup table or cabin class adjustments are missing.
