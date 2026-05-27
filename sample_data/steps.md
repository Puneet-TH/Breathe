In a new PowerShell terminal:
cd "c:\Users\ASUS\Desktop\Esg assingment"
Activate.ps1
pip install -r backend/requirements.txt
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
Frontend (React)

In another terminal:
cd "c:\Users\ASUS\Desktop\Esg assingment\frontend"
npm install
npm run dev