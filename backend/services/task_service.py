import json
from functools import lru_cache
from pathlib import Path


MODE_ID = "math_grade_2"
MODE_NAME = "小学二年级数学"
AI_STUDENT_NAME = "豆豆"
AI_STUDENT_INTRO = "我是豆豆，我是一个二年级小同学，数学有点粗心，但很想被你教会。"

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "questions.json"


@lru_cache
def load_questions():
    with DATA_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_modes():
    return [
        {
            "id": MODE_ID,
            "name": MODE_NAME,
            "description": "首版聚焦乘法意义和简单应用题。",
            "enabled": True,
        }
    ]


def get_task_list(mode=None):
    if mode and mode != MODE_ID:
        return []

    return [
        {
            "id": question["id"],
            "title": question["title"],
            "knowledge_point": question["knowledge_point"],
            "difficulty": question["difficulty"],
            "question": question["question"],
        }
        for question in load_questions()
    ]


def find_task(task_id):
    for question in load_questions():
        if question["id"] == task_id:
            return question
    return None


def build_started_task(question):
    misconceptions = question.get("misconceptions", [])
    initial_misconception = misconceptions[0]["ai_student_line"] if misconceptions else ""

    return {
        "id": question["id"],
        "title": question["title"],
        "question": question["question"],
        "knowledge_point": question["knowledge_point"],
        "difficulty": question["difficulty"],
        "teaching_goal": question["teaching_goal"],
        "ai_student_name": AI_STUDENT_NAME,
        "ai_student_intro": AI_STUDENT_INTRO,
        "initial_misconception": initial_misconception,
        "key_concepts": question["key_concepts"],
        "evaluation_focus": question["evaluation_focus"],
        "answer": question["answer"],
    }
