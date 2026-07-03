from django.conf import settings
from django.db import models


class Event(models.Model):
    STATUS_CHOICES = [
        ('pending',   'Pending Approval'),
        ('approved',  'Approved'),
        ('rejected',  'Rejected'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    title       = models.CharField(max_length=255)
    description = models.TextField()
    date        = models.DateField()
    time        = models.TimeField()
    location    = models.CharField(max_length=255)
    capacity    = models.PositiveIntegerField()
    status      = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    organizer   = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='organized_events'
    )
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['date', 'time']

    @property
    def seats_booked(self):
        return self.registrations.filter(is_cancelled=False).count()

    @property
    def seats_available(self):
        return self.capacity - self.seats_booked

    @property
    def is_full(self):
        return self.seats_available <= 0

    def __str__(self):
        return f"{self.title} ({self.date})"


class Registration(models.Model):
    event        = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    user         = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='registrations'
    )
    is_cancelled = models.BooleanField(default=False)
    registered_at= models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-registered_at']
        unique_together = ['event', 'user']

    def __str__(self):
        status = 'Cancelled' if self.is_cancelled else 'Active'
        return f"{self.user.username} → {self.event.title} [{status}]"
