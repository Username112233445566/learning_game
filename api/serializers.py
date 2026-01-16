from rest_framework import serializers
from quiz.models import Topic, Question, Answer, QuizSession, UserAnswer, Achievement, UserAchievement
from django.contrib.auth.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']

class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ['id', 'text']

class QuestionSerializer(serializers.ModelSerializer):
    answers = AnswerSerializer(many=True, read_only=True)
    
    class Meta:
        model = Question
        fields = ['id', 'text', 'difficulty', 'points', 'answers', 'explanation']

class TopicSerializer(serializers.ModelSerializer):
    question_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Topic
        fields = ['id', 'name', 'description', 'question_count', 'image']
    
    def get_question_count(self, obj):
        return obj.questions.count()

class QuizSessionSerializer(serializers.ModelSerializer):
    topic_name = serializers.CharField(source='topic.name', read_only=True)
    user_name = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = QuizSession
        fields = ['id', 'user', 'user_name', 'topic', 'topic_name', 'score', 
                 'current_question_index', 'completed', 'start_time', 'end_time']
        read_only_fields = ['user', 'score', 'current_question_index', 'completed', 'start_time', 'end_time']

class UserAnswerSerializer(serializers.ModelSerializer):
    question_text = serializers.CharField(source='question.text', read_only=True)
    selected_answer_text = serializers.CharField(source='selected_answer.text', read_only=True)
    
    class Meta:
        model = UserAnswer
        fields = ['id', 'session', 'question', 'question_text', 
                 'selected_answer', 'selected_answer_text', 'is_correct', 'answered_at']

class SubmitAnswerSerializer(serializers.Serializer):
    question_id = serializers.UUIDField()
    answer_id = serializers.UUIDField()

class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    email = serializers.EmailField(required=False)
    first_name = serializers.CharField(required=False)
    last_name = serializers.CharField(required=False)