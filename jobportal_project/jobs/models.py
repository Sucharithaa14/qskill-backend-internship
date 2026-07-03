from django.contrib.auth.models import User
from django.db import models


class Job(models.Model):
    JOB_TYPE_CHOICES = [
        ('full_time',  'Full Time'),
        ('part_time',  'Part Time'),
        ('internship', 'Internship'),
        ('contract',   'Contract'),
        ('remote',     'Remote'),
    ]

    title       = models.CharField(max_length=255)
    company     = models.CharField(max_length=255)
    location    = models.CharField(max_length=255)
    job_type    = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES, default='full_time')
    description = models.TextField()
    requirements= models.TextField(blank=True, default='')
    salary      = models.CharField(max_length=100, blank=True, default='Not disclosed')
    is_active   = models.BooleanField(default=True)
    posted_by   = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posted_jobs')
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} @ {self.company}"


class Application(models.Model):
    STATUS_CHOICES = [
        ('applied',    'Applied'),
        ('reviewed',   'Reviewed'),
        ('shortlisted','Shortlisted'),
        ('rejected',   'Rejected'),
        ('hired',      'Hired'),
    ]

    job         = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    applicant   = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    cover_letter= models.TextField(blank=True, default='')
    resume_link = models.URLField(blank=True, default='')
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    applied_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-applied_at']
        unique_together = ['job', 'applicant']   # one application per job per user

    def __str__(self):
        return f"{self.applicant.username} → {self.job.title}"
