from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    path('register/',        views.register,             name='register'),
    path('login/',           TokenObtainPairView.as_view(), name='login'),
    path('token/refresh/',   TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/',         views.profile,              name='profile'),
    path('users/',           views.list_users,           name='list-users'),
    path('users/<int:pk>/promote/', views.promote_user,  name='promote-user'),
]
