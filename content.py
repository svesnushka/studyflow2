# content.py
# Содержание курсов StudyFlow. Только данные, без логики.

COURSES = [
    {
        "id": "vscode",
        "title": "VS Code",
        "description": "Редактор, в котором мы пишем код.",
        "lessons": [
            {
                "id": "vscode-1",
                "title": "Установка и первый запуск",
                "text": (
                    "Скачайте VS Code с официального сайта code.visualstudio.com. "
                    "Установите, откройте папку проекта через File → Open Folder. "
                    "Слева — Проводник, снизу — терминал (Ctrl+`)."
                ),
            },
            {
                "id": "vscode-2",
                "title": "Полезные расширения",
                "text": (
                    "Откройте панель расширений (иконка квадратиков слева). "
                    "Установите: Python, Prettier, Russian Language Pack. "
                    "Расширения помогают писать код и подсвечивать ошибки."
                ),
            },
            {
                "id": "vscode-3",
                "title": "Горячие клавиши",
                "text": (
                    "Ctrl+P — быстрый переход к файлу. "
                    "Ctrl+Shift+P — командная палитра. "
                    "Ctrl+S — сохранить. "
                    "Ctrl+/ — закомментировать строку."
                ),
            },
        ],
    },
    {
        "id": "python",
        "title": "Основы Python",
        "description": "Первый язык: переменные, условия, циклы.",
        "lessons": [
            {
                "id": "python-1",
                "title": "Первая программа",
                "text": (
                    "print('Привет, мир!') выводит текст в консоль. "
                    "Сохраните файл как hello.py и запустите в терминале: python hello.py"
                ),
            },
            {
                "id": "python-2",
                "title": "Переменные и типы",
                "text": (
                    "x = 10 — число, name = 'Аня' — строка, flag = True — логическое. "
                    "Тип можно узнать так: print(type(x))."
                ),
            },
            {
                "id": "python-3",
                "title": "Условия",
                "text": (
                    "if x > 5:\n    print('больше')\nelse:\n    print('меньше или равно')\n"
                    "Важно соблюдать отступы — 4 пробела."
                ),
            },
            {
                "id": "python-4",
                "title": "Циклы",
                "text": (
                    "for i in range(3): print(i) — выведет 0, 1, 2. "
                    "while условие: ... — повтор, пока условие истинно."
                ),
            },
        ],
    },
    {
        "id": "htmlcss",
        "title": "HTML/CSS",
        "description": "Структура страницы и её оформление.",
        "lessons": [
            {
                "id": "html-1",
                "title": "Каркас страницы",
                "text": (
                    "<!DOCTYPE html>\n<html>\n<head>\n  <title>Страница</title>\n</head>\n"
                    "<body>\n  ...\n</body>\n</html>"
                ),
            },
            {
                "id": "html-2",
                "title": "Основные теги",
                "text": (
                    "<h1>Заголовок</h1>, <p>Абзац</p>, "
                    "<a href='https://example.com'>ссылка</a>, "
                    "<img src='cat.jpg' alt='кот'>, "
                    "<ul><li>пункт</li></ul>"
                ),
            },
            {
                "id": "css-1",
                "title": "Стили",
                "text": (
                    "body { font-family: sans-serif; background: #f5f5f5; }\n"
                    ".card { padding: 16px; border-radius: 8px; }"
                ),
            },
        ],
    },
    {
        "id": "git",
        "title": "Git",
        "description": "История изменений и работа с GitHub.",
        "lessons": [
            {
                "id": "git-1",
                "title": "Что такое Git",
                "text": (
                    "Git хранит историю изменений проекта. "
                    "Каждый коммит — это снимок состояния файлов."
                ),
            },
            {
                "id": "git-2",
                "title": "Первые команды",
                "text": (
                    "git init — создать репозиторий. "
                    "git add . — подготовить файлы. "
                    "git commit -m 'сообщение' — сохранить снимок. "
                    "git status — что изменилось."
                ),
            },
            {
                "id": "git-3",
                "title": "Удалённый репозиторий",
                "text": (
                    "git remote add origin <url> — привязать GitHub. "
                    "git push -u origin main — отправить код на GitHub."
                ),
            },
        ],
    },
]


def find_lesson(lesson_id):
    """Вернуть (course, lesson) по id урока или (None, None)."""
    for course in COURSES:
        for lesson in course["lessons"]:
            if lesson["id"] == lesson_id:
                return course, lesson
    return None, None
# ---------------------------------------------------------------
# Достижения
# ---------------------------------------------------------------
ACHIEVEMENTS = [
    {
        "id": "first_lesson",
        "title": "Первый шаг",
        "description": "Пройден первый урок.",
        "xp": 10,
    },
    {
        "id": "first_task_done",
        "title": "Дело сделано",
        "description": "Первая задача перенесена в Done.",
        "xp": 10,
    },
    {
        "id": "first_focus_session",
        "title": "Фокус-сессия",
        "description": "Проведена первая завершённая фокус-сессия (25 минут).",
        "xp": 15,
    },
    {
        "id": "five_lessons",
        "title": "Ученик",
        "description": "Пройдено 5 уроков.",
        "xp": 25,
    },
    {
        "id": "five_tasks_done",
        "title": "Продуктивность",
        "description": "5 задач выполнено.",
        "xp": 25,
    },
    {
        "id": "focus_100",
        "title": "Глубокая работа",
        "description": "100 минут таймера суммарно.",
        "xp": 40,
    },
    {
        "id": "level_3",
        "title": "Кодик растёт",
        "description": "Питомец достиг 3 уровня.",
        "xp": 30,
    },
]


def find_achievement(achievement_id):
    for a in ACHIEVEMENTS:
        if a["id"] == achievement_id:
            return a
    return None