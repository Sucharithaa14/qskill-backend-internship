from django.urls import path
from . import views

urlpatterns = [
    # Job listings
    path('',                            views.job_list_create,   name='job-list-create'),
    path('<int:pk>/',                   views.job_detail,        name='job-detail'),

    # Apply for a job
    path('<int:pk>/apply/',             views.apply_for_job,     name='apply-for-job'),

    # View all applicants for a job (poster only)
    path('<int:pk>/applications/',      views.job_applications,  name='job-applications'),
]
