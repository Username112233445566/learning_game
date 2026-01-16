from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'topics', views.TopicViewSet)
router.register(r'questions', views.QuestionViewSet, basename='question')
router.register(r'sessions', views.QuizSessionViewSet, basename='session')
router.register(r'stats', views.UserStatsViewSet, basename='stats')
router.register(r'leaderboard', views.LeaderboardViewSet, basename='leaderboard')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/', include('rest_framework.urls')),
    path('register/', views.register, name='api-register'),
]