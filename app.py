# app.py
# StudyFlow — учебный помощник для самостоятельной учёбы.
# Прогресс, задачи, уроки и достижения хранятся в SQLite (studyflow.db).

from flask import Flask, render_template, request, jsonify

import db
from content import COURSES, ACHIEVEMENTS, find_lesson

app = Flask(__name__)
db.init_db()


def public_state():
    return {
        "xp": db.get_xp(),
        "pet": db.get_pet(),
        "tasks": db.list_tasks(),
        "lessons_done": db.list_lessons_done(),
        "focus_minutes": db.get_focus_minutes(),
        "focus_sessions": db.get_focus_sessions(),
        "achievements": db.list_achievements(),
        "all_achievements": ACHIEVEMENTS,
    }


# ---------------------------------------------------------------
# Страницы
# ---------------------------------------------------------------
@app.get("/")
def index():
    return render_template("index.html", state=public_state(), courses=COURSES)


@app.get("/courses")
def courses():
    return render_template("courses.html", state=public_state(), courses=COURSES)


@app.get("/kanban")
def kanban():
    return render_template("kanban.html", state=public_state())


@app.get("/timer")
def timer():
    return render_template("timer.html", state=public_state())


@app.get("/pet")
def pet():
    return render_template("pet.html", state=public_state())


@app.get("/achievements")
def achievements():
    return render_template("achievements.html", state=public_state())


# ---------------------------------------------------------------
# API: канбан
# ---------------------------------------------------------------
@app.get("/api/tasks")
def api_tasks():
    return jsonify(db.list_tasks())


@app.post("/api/tasks")
def api_add_task():
    data = request.get_json(silent=True) or {}
    title = data.get("title") or ""
    try:
        db.add_task(title)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify(db.list_tasks())


@app.post("/api/tasks/<int:task_id>/move")
def api_move_task(task_id):
    data = request.get_json(silent=True) or {}
    status = data.get("status")
    try:
        found, awarded = db.move_task(task_id, status)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    if not found:
        return jsonify({"error": "Задача не найдена"}), 404

    new_achievements = db.check_and_unlock_achievements()

    return jsonify({
        "tasks": db.list_tasks(),
        "xp": db.get_xp(),
        "awarded": awarded,
        "new_achievements": new_achievements,
    })


@app.post("/api/tasks/<int:task_id>/delete")
def api_delete_task(task_id):
    db.delete_task(task_id)
    return jsonify(db.list_tasks())


# ---------------------------------------------------------------
# API: уроки
# ---------------------------------------------------------------
@app.post("/api/lessons/<lesson_id>/done")
def api_lesson_done(lesson_id):
    course, lesson = find_lesson(lesson_id)
    if lesson is None:
        return jsonify({"error": "Урок не найден"}), 404

    first_time = db.mark_lesson_done(lesson_id)
    if first_time:
        db.add_xp(20)

    new_achievements = db.check_and_unlock_achievements()

    return jsonify({
        "xp": db.get_xp(),
        "pet": db.get_pet(),
        "awarded": first_time,
        "new_achievements": new_achievements,
    })


# ---------------------------------------------------------------
# API: таймер
# ---------------------------------------------------------------
@app.post("/api/timer")
def api_timer():
    """
    Принимает {"seconds": N, "session_done": true|false}.
    XP и минуты начисляются за фактически прошедшие минуты.
    focus_sessions увеличивается на 1, только если session_done=True.
    """
    data = request.get_json(silent=True) or {}
    try:
        seconds = int(data.get("seconds", 0))
    except (TypeError, ValueError):
        seconds = 0

    if seconds <= 0:
        return jsonify({"error": "Некорректное время"}), 400

    minutes = seconds // 60
    if minutes > 0:
        db.add_focus_minutes(minutes)
        db.add_xp(minutes * 2)

    if data.get("session_done"):
        db.add_focus_session(1)

    new_achievements = db.check_and_unlock_achievements()

    return jsonify({
        "xp": db.get_xp(),
        "focus_minutes": db.get_focus_minutes(),
        "focus_sessions": db.get_focus_sessions(),
        "new_achievements": new_achievements,
    })


# ---------------------------------------------------------------
# API: питомец
# ---------------------------------------------------------------
@app.post("/api/pet/rename")
def api_pet_rename():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()[:24]
    if not name:
        return jsonify({"error": "Пустое имя"}), 400
    return jsonify(db.rename_pet(name))


# ---------------------------------------------------------------
# API: достижения
# ---------------------------------------------------------------
@app.get("/api/achievements")
def api_achievements():
    unlocked = set(db.list_achievements())
    result = []
    for a in ACHIEVEMENTS:
        result.append({
            **a,
            "unlocked": a["id"] in unlocked,
        })
    return jsonify(result)
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)