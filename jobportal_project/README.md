# 💼 Job Portal Management System — Django REST Framework + JWT
**QSkill Internship | Slab 2 | Backend Development**

---

## 🛠️ Tech Stack
| Layer | Technology |
|-------|-----------|
| Framework | Django 4.x + Django REST Framework |
| Auth | JWT via `djangorestframework-simplejwt` |
| Database | SQLite (dev) |
| CORS | `django-cors-headers` |

---

## 🚀 Setup & Run

```bash
cd jobportal_project
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Server: **http://127.0.0.1:8000/**

---

## 🔐 Auth Endpoints

| Method | URL | Description | Auth |
|--------|-----|-------------|------|
| POST | `/api/auth/register/` | Register | ❌ |
| POST | `/api/auth/login/` | Login → JWT tokens | ❌ |
| POST | `/api/auth/token/refresh/` | Refresh token | ❌ |
| GET  | `/api/auth/profile/` | My profile | ✅ |

```json
POST /api/auth/register/
{ "username": "john", "email": "john@example.com",
  "first_name": "John", "last_name": "Doe",
  "password": "mypass123", "password2": "mypass123" }
```

---

## 💼 Job Endpoints

| Method | URL | Description | Auth |
|--------|-----|-------------|------|
| GET  | `/api/jobs/` | List all active jobs | ✅ |
| POST | `/api/jobs/` | Post a new job | ✅ |
| GET  | `/api/jobs/<id>/` | View single job | ✅ |
| PUT/PATCH | `/api/jobs/<id>/` | Update job (poster only) | ✅ |
| DELETE | `/api/jobs/<id>/` | Delete job (poster only) | ✅ |
| GET  | `/api/jobs/<id>/applications/` | View applicants (poster only) | ✅ |

### Search & Filter Jobs
```
GET /api/jobs/?q=python             # keyword search (title/company/desc/location)
GET /api/jobs/?location=hyderabad   # by location
GET /api/jobs/?job_type=remote      # full_time | part_time | internship | contract | remote
GET /api/jobs/?company=google       # by company
GET /api/jobs/?q=developer&location=bangalore  # combined
```

### Post a Job
```json
POST /api/jobs/
{
  "title": "Backend Developer",
  "company": "TechCorp",
  "location": "Hyderabad",
  "job_type": "full_time",
  "description": "Build scalable REST APIs using Django.",
  "requirements": "2+ years experience, Python, Django, SQL",
  "salary": "6-10 LPA"
}
```

---

## 📝 Application Endpoints

| Method | URL | Description | Auth |
|--------|-----|-------------|------|
| POST   | `/api/jobs/<id>/apply/` | Apply for a job | ✅ |
| GET    | `/api/applications/` | List my applications | ✅ |
| DELETE | `/api/applications/<id>/` | Withdraw application | ✅ |

### Apply for a Job
```json
POST /api/jobs/3/apply/
{
  "cover_letter": "I am very excited about this opportunity...",
  "resume_link": "https://drive.google.com/my-resume"
}
```

### Filter My Applications
```
GET /api/applications/?status=applied
GET /api/applications/?status=shortlisted
```

---

## 🗂️ Project Structure
```
jobportal_project/
├── manage.py
├── requirements.txt
├── README.md
├── jobportal_project/
│   ├── settings.py
│   └── urls.py
├── accounts/               # Auth app
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
└── jobs/                   # Jobs & Applications
    ├── models.py           # Job, Application models
    ├── serializers.py
    ├── views.py            # All controllers
    ├── urls.py             # /api/jobs/ routes
    └── application_urls.py # /api/applications/ routes
```

---

## 🧪 cURL Examples

```bash
# Register
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"john","email":"john@test.com","first_name":"John","last_name":"Doe","password":"test1234","password2":"test1234"}'

# Login
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"john","password":"test1234"}'

# List all jobs
curl http://127.0.0.1:8000/api/jobs/ -H "Authorization: Bearer TOKEN"

# Search jobs
curl "http://127.0.0.1:8000/api/jobs/?q=python&location=hyderabad" -H "Authorization: Bearer TOKEN"

# Apply for job ID 1
curl -X POST http://127.0.0.1:8000/api/jobs/1/apply/ \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"cover_letter":"I am interested!","resume_link":"https://myresume.com"}'

# My applications
curl http://127.0.0.1:8000/api/applications/ -H "Authorization: Bearer TOKEN"

# Withdraw application ID 1
curl -X DELETE http://127.0.0.1:8000/api/applications/1/ -H "Authorization: Bearer TOKEN"
```

---

## 👩‍💻 Author
**Gangapuram Sucharitha** | QSkill Internship 2026
