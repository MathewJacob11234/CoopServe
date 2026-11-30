# CoopServe — Cooperative Gig Services Platform

A Django marketplace for household and community services. Customers can discover and request services; providers can publish listings and manage booking requests.

## Requirements
- Python 3.10+
- pip

## Run locally (Windows PowerShell)

```powershell
# 1. Open the project folder
cd coopserve_django

# 2. Create a virtual environment
py -m venv venv

# 3. Activate it
.\venv\Scripts\Activate.ps1

# 4. Install dependencies
pip install -r requirements.txt

# 5. Create database tables
python manage.py makemigrations accounts services bookings
python manage.py migrate

# 6. Create an admin account
python manage.py createsuperuser

# 7. Start the development server
python manage.py runserver
```

Open http://127.0.0.1:8000/  
Admin: http://127.0.0.1:8000/admin/

## Run locally (macOS/Linux)

```bash
cd coopserve_django
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations accounts services bookings
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## First-time demo flow
1. Register an account with role **Service Provider**.
2. Open Dashboard → Publish a service.
3. Log out.
4. Register another account with role **Customer**.
5. Browse services → open a listing → request a booking.
6. Log back in as provider and accept/reject the booking.
7. Mark an accepted booking as completed.
8. Use `/admin/` to inspect users, profiles, services and bookings.

## Django syllabus mapping

| Unit | Concepts demonstrated | Project files |
|---|---|---|
| I — Introduction | Project/app structure, settings, `django-admin`, `manage.py` | `coopserve/`, `manage.py` |
| II — Views & URLs | URL routing, path converters, request/response, redirects, 404 handling | `*/views.py`, `*/urls.py` |
| III — Templates, debugging & testing | DTL variables, loops, conditions, inheritance, messages | `templates/`, `base.html` |
| IV — Forms | ModelForms, GET filters, POST, CSRF, validation, redirects | `*/forms.py`, form templates |
| V — Models & migrations | ORM, ForeignKey, OneToOneField, CRUD, admin | `*/models.py`, `*/admin.py` |
| VI — Cookies, sessions & auth | Django login/logout, authenticated sessions, role-based access | `accounts/views.py`, `accounts/urls.py`, middleware |

## Main data relationships

- A Django `User` has one `Profile` (role, phone, city).
- A provider `User` can publish many `Service` records.
- A customer `User` can create many `Booking` records.
- Each `Booking` belongs to one `Service`.

## Notes and limitations
- This is a learning/demo project. It does not process payments, verify provider identity, send notifications, or provide live chat.
- SQLite is used for easy local setup.
- `DEBUG=True` and the development secret key are for local learning only. Do not deploy with these settings.
- For a production system, add stronger authorization tests, rate limiting, email verification, secure deployment settings, payment integration and a custom user/profile onboarding flow.
