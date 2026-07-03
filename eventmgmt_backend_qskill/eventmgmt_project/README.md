# 🎉 Event Management System — Django REST Framework + JWT
**QSkill Internship | Slab 2 | Backend Development**

---

## 🛠️ Tech Stack
| Layer | Technology |
|-------|-----------|
| Framework | Django 4.x + Django REST Framework |
| Auth | JWT via `djangorestframework-simplejwt` |
| Roles | Custom User model (user / admin) |
| Database | SQLite (dev) |
| CORS | `django-cors-headers` |

---

## 🚀 Setup & Run

```bash
cd eventmgmt_project
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate

# Create a superuser (auto gets admin role)
python manage.py createsuperuser

python manage.py runserver
```
Server: **http://127.0.0.1:8000/**

---

## 🔐 Auth Endpoints

| Method | URL | Description | Auth |
|--------|-----|-------------|------|
| POST | `/api/auth/register/` | Register (role = user by default) | ❌ |
| POST | `/api/auth/login/` | Login → JWT tokens | ❌ |
| POST | `/api/auth/token/refresh/` | Refresh access token | ❌ |
| GET/PATCH | `/api/auth/profile/` | View / update my profile | ✅ |
| GET | `/api/auth/users/` | List all users **(admin only)** | ✅ |
| PATCH | `/api/auth/users/<id>/promote/` | Promote to admin **(admin only)** | ✅ |

```json
POST /api/auth/register/
{
  "username": "sucharitha",
  "email": "s@example.com",
  "first_name": "Sucharitha",
  "last_name": "G",
  "phone": "9999999999",
  "password": "mypass123",
  "password2": "mypass123"
}
```

---

## 🎪 Event Endpoints

| Method | URL | Description | Auth |
|--------|-----|-------------|------|
| GET  | `/api/events/` | List approved events (admin sees all) | ✅ |
| POST | `/api/events/` | Create event (pending until admin approves) | ✅ |
| GET  | `/api/events/<id>/` | View single event | ✅ |
| PUT/PATCH | `/api/events/<id>/` | Update event (organizer/admin) | ✅ |
| DELETE | `/api/events/<id>/` | Delete event (organizer/admin) | ✅ |
| PATCH | `/api/events/<id>/approve/` | Approve event **(admin only)** | ✅ |
| PATCH | `/api/events/<id>/reject/` | Reject event **(admin only)** | ✅ |
| GET | `/api/events/<id>/registrations/` | View attendees (organizer/admin) | ✅ |

### Create an Event
```json
POST /api/events/
{
  "title": "Python Bootcamp",
  "description": "3-day intensive Python workshop",
  "date": "2026-07-15",
  "time": "09:00:00",
  "location": "Hyderabad",
  "capacity": 100
}
```
> ⚠️ Events created by regular users start as **pending** and need admin approval.
> Events created by admins are **auto-approved**.

### Filter & Search Events
```
GET /api/events/?q=python              # keyword search
GET /api/events/?location=hyderabad    # by location
GET /api/events/?date=2026-07-15       # by exact date
GET /api/events/?upcoming=true         # only future events
GET /api/events/?status=pending        # admin: filter by status
```

---

## 📋 Registration Endpoints

| Method | URL | Description | Auth |
|--------|-----|-------------|------|
| POST  | `/api/events/<id>/register/` | Register for an event (capacity check) | ✅ |
| GET   | `/api/registrations/` | My registrations | ✅ |
| PATCH | `/api/registrations/<id>/cancel/` | Cancel a registration | ✅ |

### Register for an Event
```
POST /api/events/3/register/
```
Validates:
- Event must be **approved**
- Event must not be in the **past**
- Cannot register for **your own** event
- Cannot register **twice**
- **Capacity check** — blocks if event is full

### My Registrations
```
GET /api/registrations/               # active only
GET /api/registrations/?cancelled=true  # include cancelled
```

---

## 👑 Admin Role Guide

1. Register normally, then promote yourself:
```bash
# Login as existing admin and call:
PATCH /api/auth/users/<your_id>/promote/
```
2. Or use `python manage.py createsuperuser` (superusers auto-get admin privileges)

Admin powers:
- See **all events** (including pending/rejected)
- **Approve / reject** events
- Update any event
- See all users and promote them
- View all attendees for any event

---

## 🗂️ Project Structure
```
eventmgmt_project/
├── manage.py
├── requirements.txt
├── README.md
├── eventmgmt_project/
│   ├── settings.py
│   └── urls.py
├── accounts/               # Custom User with roles
│   ├── models.py           # User (role: user/admin)
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
└── events/                 # Events & Registrations
    ├── models.py           # Event, Registration
    ├── serializers.py
    ├── views.py            # All controllers
    ├── urls.py             # /api/events/ routes
    └── registration_urls.py # /api/registrations/ routes
```

---

## 🧪 cURL Quick Test

```bash
# Register
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"john","email":"john@test.com","first_name":"John","last_name":"D","password":"test1234","password2":"test1234"}'

# Login → copy access token
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"john","password":"test1234"}'

# Create event
curl -X POST http://127.0.0.1:8000/api/events/ \
  -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" \
  -d '{"title":"Tech Talk","description":"AI trends","date":"2026-07-20","time":"10:00:00","location":"Hyderabad","capacity":50}'

# Admin approves
curl -X PATCH http://127.0.0.1:8000/api/events/1/approve/ \
  -H "Authorization: Bearer ADMIN_TOKEN"

# Register for event
curl -X POST http://127.0.0.1:8000/api/events/1/register/ \
  -H "Authorization: Bearer TOKEN"

# My registrations
curl http://127.0.0.1:8000/api/registrations/ -H "Authorization: Bearer TOKEN"

# Cancel
curl -X PATCH http://127.0.0.1:8000/api/registrations/1/cancel/ \
  -H "Authorization: Bearer TOKEN"
```

---

## 👩‍💻 Author
**Gangapuram Sucharitha** | QSkill Internship 2026
