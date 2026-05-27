# DECISIONS

## SAP Format
- Ambiguity: SAP data can be exported as IDoc XML or CSV.
- Choice: CSV export.
- Why: IDoc parsing requires middleware and complex mappings. CSV export is realistic for mid-market SAP clients and faster to prototype.
- PM Question: Which SAP transactions or extracts do your clients typically use for fuel/procurement exports?

## Utility Bills Format
- Ambiguity: Utility bills often come as PDF or portal CSV.
- Choice: Portal CSV export.
- Why: PDFs are brittle to parse. Portal CSV exports are common and stable across vendors.
- PM Question: Which utility providers are most common for your clients and do they allow CSV export?

## Corporate Travel Source
- Ambiguity: Use travel APIs or CSV export.
- Choice: Concur CSV export.
- Why: API access requires OAuth and procurement approvals; CSV export is realistic for evaluation and onboarding.
- PM Question: Do you expect automated API ingestion in the next quarter, or is CSV upload sufficient?

## Travel Distance Estimation
- Ambiguity: Travel CSVs do not include distance.
- Choice: Use airport code lookup and great-circle distance.
- Why: It is a standard approximation and keeps the input file realistic.
- PM Question: Do you want us to incorporate airline-specific routing or cabin class multipliers?

## Ground Transport Distance
- Ambiguity: Ground transport rows only have cost.
- Choice: Estimate distance using a simple $0.50 per km assumption.
- Why: Keeps data usable without asking for more fields while still producing emissions.
- PM Question: Is there a standard cost-per-km rate you already use for reimbursements?

## SAP Unit Normalization
- Ambiguity: SAP exports may contain liters, gallons, kg, or tonnes.
- Choice: Normalize to liters for liquid fuels; keep kg as-is and flag as suspicious due to missing emission factor.
- Why: Emission factors provided are per liter. Keeping kg allows review without dropping rows.
- PM Question: Do you have fuel density data or emission factors by mass for these fuels?

## Frontend Data Wiring
- Ambiguity: Wire the React UI to the live API or keep UI-only mock data.
- Choice: Keep UI data mocked for the prototype.
- Why: Live wiring needs pagination, auth, retries, and empty/error states; those are better handled after the core ingestion and review flows are validated.
- PM Question: Do you want the next iteration to prioritize analyst UX polish or full live data integration?
