from django.db import models
from django.contrib.auth.models import User
import uuid

class Topic(models.Model):
    """Модель для темы викторины"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, verbose_name="Название темы")
    description = models.TextField(verbose_name="Описание темы")
    created_at = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to='topics/', null=True, blank=True)
    
    class Meta:
        verbose_name = "Тема"
        verbose_name_plural = "Темы"
        ordering = ['name']
    
    def __str__(self):
        return self.name

class Question(models.Model):
    """Модель для вопроса"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField(verbose_name="Текст вопроса")
    explanation = models.TextField(verbose_name="Объяснение", blank=True)
    difficulty = models.IntegerField(
        choices=[(1, 'Легкий'), (2, 'Средний'), (3, 'Сложный')],
        default=1,
        verbose_name="Сложность"
    )
    points = models.IntegerField(default=10, verbose_name="Баллы")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"
        ordering = ['topic', 'difficulty']
    
    def __str__(self):
        return f"{self.topic.name}: {self.text[:50]}..."

class Answer(models.Model):
    """Модель для варианта ответа"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    text = models.CharField(max_length=500, verbose_name="Текст ответа")
    is_correct = models.BooleanField(default=False, verbose_name="Правильный ответ")
    
    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"
    
    def __str__(self):
        return f"{self.text[:30]}... ({'✓' if self.is_correct else '✗'})"

class QuizSession(models.Model):
    """Модель для сессии викторины"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE)
    score = models.IntegerField(default=0)
    current_question_index = models.IntegerField(default=0)
    completed = models.BooleanField(default=False)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Сессия викторины"
        verbose_name_plural = "Сессии викторины"
        ordering = ['-start_time']
    
    def __str__(self):
        return f"Сессия {self.id}: {self.topic.name} ({self.score} баллов)"

class UserAnswer(models.Model):
    """Модель для ответов пользователя"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(QuizSession, on_delete=models.CASCADE, related_name='user_answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_answer = models.ForeignKey(Answer, on_delete=models.CASCADE)
    is_correct = models.BooleanField()
    answered_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Ответ пользователя"
        verbose_name_plural = "Ответы пользователей"
        ordering = ['answered_at']

class Achievement(models.Model):
    """Модель для достижений"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=100, help_text="Название иконки или путь к изображению")
    criteria = models.JSONField(help_text="Критерии получения достижения")
    
    class Meta:
        verbose_name = "Достижение"
        verbose_name_plural = "Достижения"
    
    def __str__(self):
        return self.name

class UserAchievement(models.Model):
    """Модель для достижений пользователя"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Достижение пользователя"
        verbose_name_plural = "Достижения пользователей"
        unique_together = ['user', 'achievement']