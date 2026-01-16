from django.contrib import admin
from .models import *

@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name', 'description')
    list_filter = ('created_at',)

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'topic', 'difficulty', 'points')
    list_filter = ('topic', 'difficulty')
    search_fields = ('text', 'explanation')
    filter_horizontal = ()
    
    class AnswerInline(admin.TabularInline):
        model = Answer
        extra = 4
    
    inlines = [AnswerInline]

@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('text', 'question', 'is_correct')
    list_filter = ('is_correct', 'question__topic')
    search_fields = ('text',)

@admin.register(QuizSession)
class QuizSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'topic', 'score', 'completed', 'start_time')
    list_filter = ('completed', 'topic', 'start_time')
    readonly_fields = ('start_time', 'end_time')

@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name', 'description')