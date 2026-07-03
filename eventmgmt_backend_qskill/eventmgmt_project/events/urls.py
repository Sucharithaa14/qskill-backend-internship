from django.urls import path
from . import views

urlpatterns = [
    # Events CRUD
    path('',                              views.event_list_create,    name='event-list-create'),
    path('<int:pk>/',                     views.event_detail,         name='event-detail'),

    # Admin approval
    path('<int:pk>/approve/',             views.approve_event,        name='approve-event'),
    path('<int:pk>/reject/',              views.reject_event,         name='reject-event'),

    # Registration
    path('<int:pk>/register/',            views.register_for_event,   name='register-event'),
    path('<int:pk>/registrations/',       views.event_registrations,  name='event-registrations'),
]
