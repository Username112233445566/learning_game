from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('profile/', views.profile_view, name='profile'),
    path('leaderboard/', views.leaderboard_view, name='leaderboard'),
    path('quiz/<uuid:session_id>/', views.quiz_view, name='quiz'),
    path('quiz/guest/', views.guest_quiz_view, name='guest_quiz'),
]