from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q

from .models import Event, Registration
from .serializers import EventSerializer, EventAdminSerializer, RegistrationSerializer


# ─────────────────────────────────────────────────────────
#  EVENTS — List / Create
# ─────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def event_list_create(request):
    """
    GET  /api/events/   – view all approved events
                          filters: ?date=  ?location=  ?q=  ?status= (admin)
    POST /api/events/   – create an event (goes to 'pending' for admin approval)
    """
    if request.method == 'GET':
        # Admins can see all; regular users see only approved
        if request.user.is_admin_role():
            events = Event.objects.all()
        else:
            events = Event.objects.filter(status='approved')

        # Keyword search
        q = request.query_params.get('q')
        if q:
            events = events.filter(
                Q(title__icontains=q) | Q(description__icontains=q) | Q(location__icontains=q)
            )

        # Filter by date
        date = request.query_params.get('date')
        if date:
            events = events.filter(date=date)

        # Filter by location
        location = request.query_params.get('location')
        if location:
            events = events.filter(location__icontains=location)

        # Filter by status (admin only)
        event_status = request.query_params.get('status')
        if event_status and request.user.is_admin_role():
            events = events.filter(status=event_status)

        # Upcoming only
        upcoming = request.query_params.get('upcoming')
        if upcoming and upcoming.lower() == 'true':
            events = events.filter(date__gte=timezone.now().date())

        serializer = EventSerializer(events, many=True)
        return Response({'count': events.count(), 'events': serializer.data})

    # POST – create event
    serializer = EventSerializer(data=request.data)
    if serializer.is_valid():
        event = serializer.save(organizer=request.user)
        # Admins' events are auto-approved
        if request.user.is_admin_role():
            event.status = 'approved'
            event.save()
        return Response({
            'message': 'Event created.' + ('' if request.user.is_admin_role()
                        else ' Awaiting admin approval.'),
            'event': EventSerializer(event).data,
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─────────────────────────────────────────────────────────
#  EVENTS — Retrieve / Update / Delete
# ─────────────────────────────────────────────────────────

@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def event_detail(request, pk):
    """
    GET    /api/events/<id>/   – view event
    PUT    /api/events/<id>/   – update (organizer or admin)
    PATCH  /api/events/<id>/   – partial update
    DELETE /api/events/<id>/   – delete (organizer or admin)
    """
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return Response({'error': 'Event not found.'}, status=status.HTTP_404_NOT_FOUND)

    is_organizer = event.organizer == request.user
    is_admin     = request.user.is_admin_role()

    if request.method == 'GET':
        return Response(EventSerializer(event).data)

    if not (is_organizer or is_admin):
        return Response({'error': 'Only the organizer or an admin can modify this event.'},
                        status=status.HTTP_403_FORBIDDEN)

    if request.method in ('PUT', 'PATCH'):
        # Admins can change status; organizers cannot
        SerializerClass = EventAdminSerializer if is_admin else EventSerializer
        serializer = SerializerClass(event, data=request.data, partial=(request.method == 'PATCH'))
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Event updated.', 'event': serializer.data})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # DELETE
    event.delete()
    return Response({'message': 'Event deleted.'}, status=status.HTTP_200_OK)


# ─────────────────────────────────────────────────────────
#  ADMIN — Approve / Reject events
# ─────────────────────────────────────────────────────────

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def approve_event(request, pk):
    """PATCH /api/events/<id>/approve/  — admin approves an event."""
    if not request.user.is_admin_role():
        return Response({'error': 'Admin access required.'}, status=status.HTTP_403_FORBIDDEN)
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return Response({'error': 'Event not found.'}, status=status.HTTP_404_NOT_FOUND)

    event.status = 'approved'
    event.save()
    return Response({'message': f'"{event.title}" has been approved.', 'event': EventSerializer(event).data})


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def reject_event(request, pk):
    """PATCH /api/events/<id>/reject/  — admin rejects an event."""
    if not request.user.is_admin_role():
        return Response({'error': 'Admin access required.'}, status=status.HTTP_403_FORBIDDEN)
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return Response({'error': 'Event not found.'}, status=status.HTTP_404_NOT_FOUND)

    event.status = 'rejected'
    event.save()
    return Response({'message': f'"{event.title}" has been rejected.', 'event': EventSerializer(event).data})


# ─────────────────────────────────────────────────────────
#  REGISTRATIONS — Register / Cancel / My Registrations
# ─────────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def register_for_event(request, pk):
    """POST /api/events/<id>/register/  — register for an event."""
    try:
        event = Event.objects.get(pk=pk, status='approved')
    except Event.DoesNotExist:
        return Response({'error': 'Event not found or not yet approved.'}, status=status.HTTP_404_NOT_FOUND)

    if event.organizer == request.user:
        return Response({'error': 'You cannot register for your own event.'}, status=status.HTTP_400_BAD_REQUEST)

    if event.date < timezone.now().date():
        return Response({'error': 'Cannot register for a past event.'}, status=status.HTTP_400_BAD_REQUEST)

    # Check if already registered (even if previously cancelled — allow re-register)
    reg, created = Registration.objects.get_or_create(event=event, user=request.user)

    if not created:
        if not reg.is_cancelled:
            return Response({'error': 'You are already registered for this event.'}, status=status.HTTP_400_BAD_REQUEST)
        # Re-registering after cancellation
        if event.is_full:
            return Response({'error': f'Sorry, "{event.title}" is fully booked ({event.capacity} seats).'}, status=status.HTTP_400_BAD_REQUEST)
        reg.is_cancelled = False
        reg.cancelled_at = None
        reg.save()
        return Response({'message': f'Re-registered for "{event.title}" successfully.', 'registration': RegistrationSerializer(reg).data})

    # New registration — check capacity
    if event.is_full:
        reg.delete()
        return Response({'error': f'Sorry, "{event.title}" is fully booked ({event.capacity} seats).'}, status=status.HTTP_400_BAD_REQUEST)

    return Response({
        'message': f'Registered for "{event.title}" successfully.',
        'seats_remaining': event.seats_available - 1,
        'registration': RegistrationSerializer(reg).data,
    }, status=status.HTTP_201_CREATED)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def cancel_registration(request, pk):
    """PATCH /api/registrations/<id>/cancel/  — cancel a registration."""
    try:
        reg = Registration.objects.get(pk=pk, user=request.user)
    except Registration.DoesNotExist:
        return Response({'error': 'Registration not found.'}, status=status.HTTP_404_NOT_FOUND)

    if reg.is_cancelled:
        return Response({'error': 'Registration is already cancelled.'}, status=status.HTTP_400_BAD_REQUEST)

    reg.is_cancelled = True
    reg.cancelled_at = timezone.now()
    reg.save()
    return Response({'message': f'Registration for "{reg.event.title}" cancelled.', 'registration': RegistrationSerializer(reg).data})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_registrations(request):
    """GET /api/registrations/  — list all my event registrations."""
    regs = Registration.objects.filter(user=request.user)

    show_cancelled = request.query_params.get('cancelled', 'false').lower() == 'true'
    if not show_cancelled:
        regs = regs.filter(is_cancelled=False)

    serializer = RegistrationSerializer(regs, many=True)
    return Response({'count': regs.count(), 'registrations': serializer.data})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def event_registrations(request, pk):
    """GET /api/events/<id>/registrations/  — organizer or admin sees all attendees."""
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return Response({'error': 'Event not found.'}, status=status.HTTP_404_NOT_FOUND)

    if event.organizer != request.user and not request.user.is_admin_role():
        return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

    regs = event.registrations.filter(is_cancelled=False)
    serializer = RegistrationSerializer(regs, many=True)
    return Response({
        'event': event.title,
        'capacity': event.capacity,
        'seats_booked': event.seats_booked,
        'seats_available': event.seats_available,
        'attendees': serializer.data,
    })
