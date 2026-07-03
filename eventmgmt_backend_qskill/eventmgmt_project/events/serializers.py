from rest_framework import serializers
from django.utils import timezone
from .models import Event, Registration


class EventSerializer(serializers.ModelSerializer):
    organizer      = serializers.StringRelatedField(read_only=True)
    seats_booked   = serializers.ReadOnlyField()
    seats_available= serializers.ReadOnlyField()
    is_full        = serializers.ReadOnlyField()

    class Meta:
        model  = Event
        fields = [
            'id', 'title', 'description', 'date', 'time', 'location',
            'capacity', 'seats_booked', 'seats_available', 'is_full',
            'status', 'organizer', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'status', 'organizer', 'created_at', 'updated_at']

    def validate_date(self, value):
        if value < timezone.now().date():
            raise serializers.ValidationError('Event date cannot be in the past.')
        return value


class EventAdminSerializer(EventSerializer):
    """Admin version — allows status to be set."""
    class Meta(EventSerializer.Meta):
        read_only_fields = ['id', 'organizer', 'created_at', 'updated_at']


class RegistrationSerializer(serializers.ModelSerializer):
    user        = serializers.StringRelatedField(read_only=True)
    event_title = serializers.CharField(source='event.title', read_only=True)
    event_date  = serializers.DateField(source='event.date', read_only=True)
    event_location = serializers.CharField(source='event.location', read_only=True)

    class Meta:
        model  = Registration
        fields = [
            'id', 'event', 'event_title', 'event_date', 'event_location',
            'user', 'is_cancelled', 'registered_at', 'cancelled_at',
        ]
        read_only_fields = ['id', 'user', 'is_cancelled', 'registered_at', 'cancelled_at']
