from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from .models import Topic, QuizSession
from django.contrib.auth import logout
from django.views.decorators.http import require_POST

def home(request):
    topics = Topic.objects.all()
    return render(request, 'quiz/home.html', {'topics': topics})

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('home')
        else:
            messages.error(request, 'Ошибка регистрации. Проверьте данные.')
    else:
        form = UserCreationForm()
    
    return render(request, 'registration/register.html', {'form': form})

@login_required
def profile_view(request):
    return render(request, 'quiz/profile.html')

@login_required
def quiz_view(request, session_id):
    session = get_object_or_404(QuizSession, id=session_id, user=request.user)
    return render(request, 'quiz/quiz.html', {'session': session})

def guest_quiz_view(request):
    topic_id = request.GET.get('topic')
    topic = get_object_or_404(Topic, id=topic_id)
    return render(request, 'quiz/guest_quiz.html', {'topic': topic})

def leaderboard_view(request):
    return render(request, 'quiz/leaderboard.html')

@require_POST
@login_required
def logout_view(request):
    logout(request)
    return redirect('home')