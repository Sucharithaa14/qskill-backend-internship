from django.urls import path
from . import views

urlpatterns = [
    path('',            views.my_registrations,    name='my-registrations'),
    path('<int:pk>/cancel/', views.cancel_registration, name='cancel-registration'),
]
