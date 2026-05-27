# TRADEOFFS

1. Did not implement a real emission factor database or versioning. The app uses hardcoded constants; a production system should track factor versions and effective dates.
2. Did not implement authentication or roles. A real system needs client admins, analysts, and auditors with different permissions.
3. Did not implement PDF ingestion for utility bills or receipts. PDF extraction requires OCR or document parsing and is out of scope.
4. Did not wire the React UI to live API data. The UI demonstrates workflow and UX, but wiring would require API pagination, auth, and error handling beyond the 4-day scope.
