from services.task_service import find_task


def build_mock_evaluation_report(task_id, messages, completed):
    task = find_task(task_id)
    if task is None:
        return None

    student_message_count = sum(
        1 for message in messages if message.get("role") == "student_teacher"
    )
    feynman_score = _calculate_feynman_score(
        task_id=task_id,
        completed=completed,
        student_message_count=student_message_count,
    )

    report = {
        "task_id": task["id"],
        "title": task["title"],
        "knowledge_point": task["knowledge_point"],
        "feynman_score": feynman_score,
        "dimensions": _build_dimensions(feynman_score, student_message_count),
        "mastered_points": _build_mastered_points(task, student_message_count),
        "unclear_points": _build_unclear_points(task),
        "next_suggestion": _build_next_suggestion(task),
        "parent_summary": _build_parent_summary(task, feynman_score),
    }
    return report


def _calculate_feynman_score(task_id, completed, student_message_count):
    if not completed:
        base_score = 50
        lower_bound = 40
        upper_bound = 60
    elif student_message_count >= 3:
        base_score = 90
        lower_bound = 85
        upper_bound = 95
    elif student_message_count == 2:
        base_score = 80
        lower_bound = 75
        upper_bound = 85
    elif student_message_count == 1:
        base_score = 68
        lower_bound = 60
        upper_bound = 75
    else:
        base_score = 55
        lower_bound = 40
        upper_bound = 60

    task_offset = (sum(ord(char) for char in task_id) % 7) - 3
    return _clamp(base_score + task_offset, lower_bound, upper_bound)


def _build_dimensions(feynman_score, student_message_count):
    explanation_bonus = min(student_message_count * 3, 9)
    return {
        "answer_correctness": 90,
        "concept_explanation": _clamp(feynman_score + explanation_bonus - 2, 45, 95),
        "misconception_correction": _clamp(
            feynman_score + explanation_bonus,
            45,
            96,
        ),
        "transfer_ability": _clamp(feynman_score - 10, 35, 90),
        "expression_clarity": _clamp(feynman_score + 3, 45, 95),
    }


def _build_mastered_points(task, student_message_count):
    focus_items = task.get("evaluation_focus", [])
    key_concepts = task.get("key_concepts", [])
    points = []

    if focus_items:
        points.append(f"能关注：{focus_items[0]}")
    if len(focus_items) > 1 and student_message_count >= 2:
        points.append(f"能补充说明：{focus_items[1]}")
    if key_concepts:
        points.append(f"能围绕“{key_concepts[-1]}”进行讲解")

    return points[:3]


def _build_unclear_points(task):
    misconceptions = task.get("misconceptions", [])
    if len(misconceptions) > 1:
        misconception = misconceptions[1]
    elif misconceptions:
        misconception = misconceptions[0]
    else:
        return [f"对“{task['knowledge_point']}”的变式迁移表达还可以继续加强"]

    return [
        f"对“{misconception['type']}”还可以继续加强：{misconception['ai_student_line']}"
    ]


def _build_next_suggestion(task):
    knowledge_point = task.get("knowledge_point", "当前知识点")
    return (
        f"下一题建议继续练习“{knowledge_point}”相关应用题，"
        "并尝试用画图或举例的方式解释。"
    )


def _build_parent_summary(task, feynman_score):
    if feynman_score >= 85:
        level = "已经能较清楚地讲出核心思路"
    elif feynman_score >= 75:
        level = "能够讲出主要思路，但还需要继续练习表达完整性"
    else:
        level = "还需要在概念解释和误区纠正上多练习"

    return (
        f"孩子在“{task['knowledge_point']}”上{level}。"
        "当前 mock 诊断仅用于本地演示，后续可接入真实评估。"
    )


def _clamp(value, lower_bound, upper_bound):
    return max(lower_bound, min(value, upper_bound))
