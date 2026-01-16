import os
import django
import sys
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'learning_game.settings')

try:
    django.setup()
except Exception as e:
    print(f"Ошибка настройки Django: {e}")
    sys.exit(1)

from django.contrib.auth.models import User
from quiz.models import Topic, Question, Answer, Achievement

def create_test_data():
    print("=== Заполнение базы данных тестовыми данными ===")
    
    users_data = [
        {'username': 'student1', 'email': 'student1@school.ru', 'first_name': 'Иван', 'last_name': 'Петров'},
        {'username': 'student2', 'email': 'student2@school.ru', 'first_name': 'Мария', 'last_name': 'Сидорова'},
        {'username': 'teacher', 'email': 'teacher@school.ru', 'first_name': 'Анна', 'last_name': 'Иванова'},
        {'username': 'admin', 'email': 'admin@school.ru', 'first_name': 'Админ', 'last_name': 'Админов'},
    ]
    
    for user_data in users_data:
        user, created = User.objects.get_or_create(
            username=user_data['username'],
            defaults=user_data
        )
        if created:
            user.set_password('password123')
            user.save()
            print(f"✓ Создан пользователь: {user.username}")
    
    topics = [
        ('Математика', 'Царица наук: алгебра, геометрия, арифметика'),
        ('Физика', 'Законы природы и вселенной'),
        ('Химия', 'Наука о веществах и их превращениях'),
        ('Биология', 'Изучение жизни и живых организмов'),
        ('Информатика', 'Программирование и компьютерные науки'),
        ('История', 'Изучение прошлого человечества'),
        ('География', 'Наука о Земле, странах и народах'),
        ('Литература', 'Мировая и русская литература'),
        ('Английский язык', 'Изучение английского языка'),
        ('Обществознание', 'Человек и общество'),
    ]
    
    created_topics = []
    for name, description in topics:
        topic, created = Topic.objects.get_or_create(
            name=name,
            defaults={'description': description}
        )
        if created:
            created_topics.append(topic)
            print(f"✓ Создана тема: {name}")
    
    questions_data = {
        'Математика': [
            {
                'text': 'Чему равно значение выражения: 15 + 7 × 3?',
                'difficulty': 2,
                'points': 15,
                'explanation': 'Сначала выполняется умножение: 7 × 3 = 21, затем сложение: 15 + 21 = 36',
                'answers': [
                    {'text': '36', 'is_correct': True},
                    {'text': '66', 'is_correct': False},
                    {'text': '44', 'is_correct': False},
                    {'text': '22', 'is_correct': False},
                ]
            },
            {
                'text': 'Что такое простое число?',
                'difficulty': 1,
                'points': 10,
                'explanation': 'Простое число - это натуральное число больше 1, которое имеет только два делителя: 1 и само себя.',
                'answers': [
                    {'text': 'Число, которое делится только на 1 и на себя', 'is_correct': True},
                    {'text': 'Число, которое делится на 2', 'is_correct': False},
                    {'text': 'Любое натуральное число', 'is_correct': False},
                    {'text': 'Число с десятичной дробью', 'is_correct': False},
                ]
            },
            {
                'text': 'Чему равно π с точностью до двух знаков после запятой?',
                'difficulty': 1,
                'points': 10,
                'explanation': 'Число π приблизительно равно 3.14',
                'answers': [
                    {'text': '3.14', 'is_correct': True},
                    {'text': '3.15', 'is_correct': False},
                    {'text': '2.71', 'is_correct': False},
                    {'text': '1.41', 'is_correct': False},
                ]
            },
        ],
        'История': [
            {
                'text': 'Кто написал "Слово о полку Игореве"?',
                'difficulty': 3,
                'points': 20,
                'explanation': 'Автор произведения неизвестен, это один из самых известных памятников древнерусской литературы.',
                'answers': [
                    {'text': 'Автор неизвестен', 'is_correct': True},
                    {'text': 'Ломоносов М.В.', 'is_correct': False},
                    {'text': 'Пушкин А.С.', 'is_correct': False},
                    {'text': 'Карамзин Н.М.', 'is_correct': False},
                ]
            },
            {
                'text': 'В каком году произошла Куликовская битва?',
                'difficulty': 2,
                'points': 15,
                'explanation': 'Куликовская битва произошла 8 сентября 1380 года между русскими войсками под командованием Дмитрия Донского и войсками Золотой Орды.',
                'answers': [
                    {'text': '1380', 'is_correct': True},
                    {'text': '1240', 'is_correct': False},
                    {'text': '1480', 'is_correct': False},
                    {'text': '1580', 'is_correct': False},
                ]
            },
        ],
        'География': [
            {
                'text': 'Какая страна самая большая по площади?',
                'difficulty': 1,
                'points': 10,
                'explanation': 'Россия - самая большая страна в мире по площади (17 098 246 км²).',
                'answers': [
                    {'text': 'Россия', 'is_correct': True},
                    {'text': 'Канада', 'is_correct': False},
                    {'text': 'Китай', 'is_correct': False},
                    {'text': 'США', 'is_correct': False},
                ]
            },
            {
                'text': 'Столица Франции?',
                'difficulty': 1,
                'points': 10,
                'explanation': 'Столица Франции - Париж, один из самых известных городов мира.',
                'answers': [
                    {'text': 'Париж', 'is_correct': True},
                    {'text': 'Лондон', 'is_correct': False},
                    {'text': 'Берлин', 'is_correct': False},
                    {'text': 'Мадрид', 'is_correct': False},
                ]
            },
        ],
        'Биология': [
            {
                'text': 'Сколько хромосом у человека?',
                'difficulty': 1,
                'points': 10,
                'explanation': 'У человека 46 хромосом (23 пары).',
                'answers': [
                    {'text': '46', 'is_correct': True},
                    {'text': '23', 'is_correct': False},
                    {'text': '48', 'is_correct': False},
                    {'text': '24', 'is_correct': False},
                ]
            },
        ],
        'Информатика': [
            {
                'text': 'Что такое HTML?',
                'difficulty': 1,
                'points': 10,
                'explanation': 'HTML (HyperText Markup Language) - язык разметки для создания веб-страниц.',
                'answers': [
                    {'text': 'Язык разметки для создания веб-страниц', 'is_correct': True},
                    {'text': 'Язык программирования', 'is_correct': False},
                    {'text': 'База данных', 'is_correct': False},
                    {'text': 'Операционная система', 'is_correct': False},
                ]
            },
        ],
    }
    
    for topic in created_topics:
        if topic.name in questions_data:
            for q_data in questions_data[topic.name]:
                if not Question.objects.filter(text=q_data['text'], topic=topic).exists():
                    question = Question.objects.create(
                        topic=topic,
                        text=q_data['text'],
                        difficulty=q_data['difficulty'],
                        points=q_data['points'],
                        explanation=q_data['explanation']
                    )
                    
                    for answer_data in q_data['answers']:
                        Answer.objects.create(
                            question=question,
                            text=answer_data['text'],
                            is_correct=answer_data['is_correct']
                        )
                    
                    print(f"✓ Создан вопрос: {q_data['text'][:50]}...")
    
    Achievement.objects.all().delete()
    print("✓ Удалены старые достижения")
    
    mandatory_achievements = [
        {
            'name': 'Новичок',
            'description': 'Пройдите первую викторину',
            'icon': 'beginner',
            'criteria': {'quizzes_completed': 1}
        },
        {
            'name': 'Математический гений',
            'description': 'Наберите 100 баллов в математике',
            'icon': 'math',
            'criteria': {'topic': 'Математика', 'score': 100}
        },
        {
            'name': 'Всезнайка',
            'description': 'Пройдите викторины по всем темам',
            'icon': 'all-knowing',
            'criteria': {'topics_completed': 5}
        },
    ]
    
    additional_achievements = [
        {
            'name': 'Отличник',
            'description': 'Наберите 100+ баллов в одной викторине',
            'icon': 'star',
            'criteria': {'score': 100}
        },
        {
            'name': 'Эрудит',
            'description': 'Пройдите викторины по 5 разным темам',
            'icon': 'brain',
            'criteria': {'topics_completed': 5}
        },
        {
            'name': 'Перфекционист',
            'description': 'Ответьте правильно на все вопросы в викторине',
            'icon': 'crown',
            'criteria': {'perfect_score': True}
        },
        {
            'name': 'Историк',
            'description': 'Пройдите 5 викторин по истории',
            'icon': 'history',
            'criteria': {'topic': 'История', 'quizzes_completed': 5}
        },
        {
            'name': 'Географ',
            'description': 'Пройдите 5 викторин по географии',
            'icon': 'globe',
            'criteria': {'topic': 'География', 'quizzes_completed': 5}
        },
        {
            'name': 'Биолог',
            'description': 'Пройдите 5 викторин по биологии',
            'icon': 'dna',
            'criteria': {'topic': 'Биология', 'quizzes_completed': 5}
        },
        {
            'name': 'Программист',
            'description': 'Пройдите 5 викторин по информатике',
            'icon': 'code',
            'criteria': {'topic': 'Информатика', 'quizzes_completed': 5}
        },
    ]
    
    all_achievements = mandatory_achievements + additional_achievements
    
    for ach_data in all_achievements:
        achievement, created = Achievement.objects.get_or_create(
            name=ach_data['name'],
            defaults={
                'description': ach_data['description'],
                'icon': ach_data['icon'],
                'criteria': ach_data['criteria']
            }
        )
        if created:
            print(f"✓ Создано достижение: {achievement.name}")
        else:
            print(f"✓ Обновлено достижение: {achievement.name}")
    
    print("\n" + "="*50)
    print("✅ Тестовые данные успешно созданы!")
    print("="*50)
    print("\nСоздано:")
    print(f"- Пользователей: {User.objects.count()}")
    print(f"- Тем: {Topic.objects.count()}")
    print(f"- Вопросов: {Question.objects.count()}")
    print(f"- Ответов: {Answer.objects.count()}")
    print(f"- Достижений: {Achievement.objects.count()}")
    
    print("\nДля входа используйте:")
    print("Логин: student1 | Пароль: password123")
    print("Логин: admin | Пароль: password123")

if __name__ == '__main__':
    create_test_data()