from django.contrib import admin
from .models import Event, Registration


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display  = ['title', 'date', 'time', 'location', 'capacity',
                     'seats_booked', 'status', 'organizer']
    list_filter   = ['status', 'date', 'location']
    search_fields = ['title', 'description', 'location']
    actions       = ['approve_events', 'reject_events']

    def approve_events(self, request, queryset):
        queryset.update(status='approved')
    approve_events.short_description = 'Approve selected events'

    def reject_events(self, request, queryset):
        queryset.update(status='rejected')
    reject_events.short_description = 'Reject selected events'


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display  = ['user', 'event', 'is_cancelled', 'registered_at']
    list_filter   = ['is_cancelled', 'event']
    search_fields = ['user__username', 'event__title']
