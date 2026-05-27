# Breathe ESG Intern Assignment

This repo contains a Django REST API backend and a React frontend for the Breathe ESG ingestion and review workflow.

## What is included
- Django backend with clients, ingestion jobs, raw rows, emissions, and audit log models
- CSV parsers for SAP fuel, utility electricity, and corporate travel data
- React UI showing dashboard, upload, jobs, review queue, and approved records
- Sample CSV data and required assignment documents

## Local run
Backend:
1. Configure backend/.env
2. Activate venv and install deps: pip install -r backend/requirements.txt
3. Run: python manage.py makemigrations && python manage.py migrate
4. Start: python manage.py runserver

Frontend:
1. cd frontend
2. npm install
3. npm run dev

## Note
The current React UI uses mocked data to demonstrate the analyst workflow and review UX. The backend APIs are complete and ready to wire to the UI.
