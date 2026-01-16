from rest_framework import viewsets, status, generics
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Sum, Count
from django.contrib.auth.models import User
from django.contrib.auth import login
import json

from quiz.models import Topic, Question, Answer, QuizSession, UserAnswer, Achievement, UserAchievement
from .serializers import *

class TopicViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = TopicSerializer
    queryset = Topic.objects.all()

class QuestionViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = QuestionSerializer
    queryset = Question.objects.all()
    
    def get_queryset(self):
        topic_id = self.request.query_params.get('topic', None)
        difficulty = self.request.query_params.get('difficulty', None)
        limit = self.request.query_params.get('limit', 10)
        
        queryset = Question.objects.all()
        
        if topic_id:
            queryset = queryset.filter(topic_id=topic_id)
        
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        
        return queryset.order_by('?')[:int(limit)]
    
class QuizSessionViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = QuizSessionSerializer
    
    def get_queryset(self):
        return QuizSession.objects.filter(user=self.request.user)
    
    def create(self, request):
        """Создание новой сессии викторины"""
        topic_id = request.data.get('topic_id')
        topic = get_object_or_404(Topic, id=topic_id)
        
        QuizSession.objects.filter(
            user=request.user,
            topic=topic,
            completed=False
        ).update(completed=True, end_time=timezone.now())
        
        session = QuizSession.objects.create(
            user=request.user,
            topic=topic,
            score=0,
            current_question_index=0,
            completed=False
        )
        
        serializer = self.get_serializer(session)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'])
    def current_question(self, request, pk=None):
        """Получение текущего вопроса для сессии"""
        session = self.get_object()
        
        if session.completed:
            return Response({'detail': 'Викторина завершена'})
        
        questions = session.topic.questions.all().order_by('difficulty')
        
        if session.current_question_index >= len(questions):
            session.completed = True
            session.end_time = timezone.now()
            session.save()
            return Response({'detail': 'Вопросы закончились', 'completed': True})
        
        question = questions[session.current_question_index]
        serializer = QuestionSerializer(question)
        
        return Response({
            'question': serializer.data,
            'question_number': session.current_question_index + 1,
            'total_questions': len(questions),
            'score': session.score
        })
    
    @action(detail=True, methods=['post'])
    def submit_answer(self, request, pk=None):
        """Отправка ответа на вопрос"""
        session = self.get_object()
        
        if session.completed:
            return Response({'detail': 'Викторина уже завершена'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        question_id = request.data.get('question_id')
        answer_id = request.data.get('answer_id')
        
        question = get_object_or_404(Question, id=question_id)
        selected_answer = get_object_or_404(Answer, id=answer_id)
        
        is_correct = selected_answer.is_correct
        
        user_answer = UserAnswer.objects.create(
            session=session,
            question=question,
            selected_answer=selected_answer,
            is_correct=is_correct
        )
        
        if is_correct:
            time_bonus = int(request.data.get('time_bonus', 0))
            total_points = question.points + time_bonus
            
            session.score += total_points
        else:
            total_points = 0
        
        session.current_question_index += 1
        questions_count = session.topic.questions.count()
        if session.current_question_index >= questions_count:
            session.completed = True
            session.end_time = timezone.now()
        
        session.save()
        
        self.check_achievements(request.user, session)
        
        return Response({
            'is_correct': is_correct,
            'correct_answer_id': question.answers.filter(is_correct=True).first().id,
            'explanation': question.explanation,
            'points_earned': total_points if is_correct else 0,
            'total_score': session.score,
            'completed': session.completed
        })
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Досрочное завершение викторины"""
        session = self.get_object()
        
        if not session.completed:
            session.completed = True
            session.end_time = timezone.now()
            session.save()
            
            self.check_achievements(request.user, session)
        
        return Response({'detail': 'Викторина завершена', 'score': session.score})
    
    def check_achievements(self, user, session):
        """Проверка и выдача достижений"""
        try:
            if QuizSession.objects.filter(user=user, completed=True).count() == 1:
                achievement, created = Achievement.objects.get_or_create(
                    name='Новичок',
                    defaults={
                        'description': 'Пройдите первую викторину',
                        'icon': 'beginner',
                        'criteria': {'quizzes_completed': 1}
                    }
                )
                UserAchievement.objects.get_or_create(user=user, achievement=achievement)
            
            if session.topic.name == 'Математика' and session.score >= 100:
                achievement, created = Achievement.objects.get_or_create(
                    name='Математический гений',
                    defaults={
                        'description': 'Наберите 100 баллов в математике',
                        'icon': 'math',
                        'criteria': {'topic': 'Математика', 'score': 100}
                    }
                )
                UserAchievement.objects.get_or_create(user=user, achievement=achievement)
            
            completed_topics = QuizSession.objects.filter(
                user=user, 
                completed=True
            ).values('topic').distinct().count()
            
            if completed_topics >= 5:
                achievement, created = Achievement.objects.get_or_create(
                    name='Всезнайка',
                    defaults={
                        'description': 'Пройдите викторины по всем темам',
                        'icon': 'all-knowing',
                        'criteria': {'topics_completed': 5}
                    }
                )
                UserAchievement.objects.get_or_create(user=user, achievement=achievement)
                
            if session.score >= 100:
                achievement, created = Achievement.objects.get_or_create(
                    name='Отличник',
                    defaults={
                        'description': 'Наберите 100+ баллов в одной викторине',
                        'icon': 'star',
                        'criteria': {'score': 100}
                    }
                )
                UserAchievement.objects.get_or_create(user=user, achievement=achievement)
                
            total_questions = session.topic.questions.count()
            if total_questions > 0:
                correct_answers = UserAnswer.objects.filter(
                    session=session,
                    is_correct=True
                ).count()
                
                if correct_answers == total_questions:
                    achievement, created = Achievement.objects.get_or_create(
                        name='Перфекционист',
                        defaults={
                            'description': 'Ответьте правильно на все вопросы в викторине',
                            'icon': 'crown',
                            'criteria': {'perfect_score': True}
                        }
                    )
                    UserAchievement.objects.get_or_create(user=user, achievement=achievement)
                
        except Exception as e:
            print(f"Ошибка при проверке достижений: {e}")
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Ошибка при проверке достижений: {e}")

class UserStatsViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        """Получение статистики пользователя"""
        user = request.user
        
        total_sessions = QuizSession.objects.filter(user=user, completed=True).count()
        total_score = QuizSession.objects.filter(user=user).aggregate(Sum('score'))['score__sum'] or 0
        
        topics_stats = []
        topics = Topic.objects.all()
        
        for topic in topics:
            sessions = QuizSession.objects.filter(user=user, topic=topic, completed=True)
            topic_score = sessions.aggregate(Sum('score'))['score__sum'] or 0
            topic_count = sessions.count()
            
            if topic_count > 0:
                topics_stats.append({
                    'topic': topic.name,
                    'sessions_count': topic_count,
                    'total_score': topic_score,
                    'average_score': topic_score / topic_count
                })
        
        achievements = UserAchievement.objects.filter(user=user).select_related('achievement')
        achievements_list = [
            {
                'name': ua.achievement.name,
                'description': ua.achievement.description,
                'icon': ua.achievement.icon,
                'earned_at': ua.earned_at
            }
            for ua in achievements
        ]
        
        return Response({
            'user': {
                'username': user.username,
                'first_name': user.first_name,
                'last_name': user.last_name
            },
            'stats': {
                'total_sessions': total_sessions,
                'total_score': total_score,
                'topics_stats': topics_stats
            },
            'achievements': achievements_list
        })


from rest_framework.renderers import JSONRenderer

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """Регистрация нового пользователя"""
    from django.contrib.auth.models import User
    
    username = request.data.get('username')
    password = request.data.get('password')
    email = request.data.get('email', '')
    first_name = request.data.get('first_name', '')
    last_name = request.data.get('last_name', '')
    
    if not username or not password:
        return Response({'error': 'Username и password обязательны'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    if User.objects.filter(username=username).exists():
        return Response({'error': 'Пользователь с таким именем уже существует'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.create_user(
            username=username,
            password=password,
            email=email,
            first_name=first_name,
            last_name=last_name
        )
    except Exception as e:
        return Response({'error': str(e)}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    from django.contrib.auth import authenticate, login
    user = authenticate(username=username, password=password)
    if user:
        login(request, user)
        return Response({
            'message': 'Пользователь успешно зарегистрирован',
            'user': {
                'id': user.id,
                'username': user.username,
                'first_name': user.first_name,
                'last_name': user.last_name
            }
        }, status=status.HTTP_201_CREATED)
    else:
        return Response({
            'message': 'Пользователь создан, но не удалось выполнить вход',
            'user': {
                'id': user.id,
                'username': user.username,
            }
        }, status=status.HTTP_201_CREATED)

class LeaderboardViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]
    
    def list(self, request):
        """Получение рейтинга игроков"""
        from django.db.models import Sum, Count, Avg, Q
        
        show_all = request.query_params.get('all', 'false').lower() == 'true'
        limit = None if show_all else 20
        
        top_players = User.objects.annotate(
            total_score=Sum('quizsession__score', filter=Q(quizsession__completed=True)),
            total_sessions=Count('quizsession', filter=Q(quizsession__completed=True)),
            avg_score=Avg('quizsession__score', filter=Q(quizsession__completed=True))
        ).filter(
            total_score__isnull=False,
            total_sessions__gt=0
        ).order_by('-total_score')
        
        if limit:
            top_players = top_players[:limit]
        
        leaderboard_data = []
        for rank, user in enumerate(top_players, start=1):
            leaderboard_data.append({
                'rank': rank,
                'username': user.username,
                'total_score': user.total_score or 0,
                'total_sessions': user.total_sessions or 0,
                'average_score': user.avg_score or 0
            })
        
        return Response(leaderboard_data)

