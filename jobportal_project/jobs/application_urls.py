from django.urls import path
from . import views

urlpatterns = [
    path('',          views.my_applications,   name='my-applications'),
    path('<int:pk>/', views.delete_application, name='delete-application'),
]
