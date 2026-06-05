from services.task_service import find_task, load_questions


def build_next_task_recommendation(current_task_id, report):
    current_task = find_task(current_task_id)
    questions = load_questions()

    if current_task is None:
        return None

    report = report or {}
    weak_text = " ".join(report.get("unclear_points", []))
    suggestion_text = report.get("next_suggestion", "")
    combined_text = f"{weak_text} {suggestion_text}"

    target_knowledge_point = _select_target_knowledge_point(current_task, combined_text)
    recommended_task = _find_by_knowledge_point(
        questions=questions,
        knowledge_point=target_knowledge_point,
        current_task_id=current_task_id,
    )

    if recommended_task is None:
        recommended_task = _find_next_by_order(questions, current_task_id)

    return {
        "task": _build_task_summary(recommended_task),
        "reason": _build_reason(current_task, recommended_task, combined_text),
        "focus": _build_focus(recommended_task),
        "status": "mock",
    }


def _select_target_knowledge_point(current_task, combined_text):
    if (
        "3×4" in combined_text
        or "4×3" in combined_text
        or "3x4" in combined_text
        or "4x3" in combined_text
        or "情境区别" in combined_text
        or "情境" in combined_text
        or "因子含义" in combined_text
    ):
        return "乘法交换律在情境中的区别"

    if "几组几个" in combined_text:
        return "几组几个"

    current_knowledge_point = current_task.get("knowledge_point")
    if current_knowledge_point == "乘法的意义":
        return "几组几个"
    if current_knowledge_point == "几组几个":
        return "乘法和加法的区别"

    return None


def _find_by_knowledge_point(questions, knowledge_point, current_task_id):
    if not knowledge_point:
        return None

    for question in questions:
        if (
            question["id"] != current_task_id
            and question.get("knowledge_point") == knowledge_point
        ):
            return question

    return None


def _find_next_by_order(questions, current_task_id):
    if not questions:
        return None

    for index, question in enumerate(questions):
        if question["id"] == current_task_id:
            next_index = (index + 1) % len(questions)
            if questions[next_index]["id"] != current_task_id:
                return questions[next_index]

    return questions[0]


def _build_task_summary(task):
    return {
        "id": task["id"],
        "title": task["title"],
        "question": task["question"],
        "knowledge_point": task["knowledge_point"],
        "difficulty": task["difficulty"],
    }


def _build_reason(current_task, recommended_task, combined_text):
    current_knowledge_point = current_task.get("knowledge_point", "上一题")
    recommended_knowledge_point = recommended_task.get("knowledge_point", "下一题")

    if "3×4" in combined_text or "4×3" in combined_text or "因子含义" in combined_text:
        return (
            "你在上一题中已经能解释基本思路，但对乘法算式在具体故事里的含义还需要加强，"
            f"所以推荐“{recommended_task['title']}”来练习{recommended_knowledge_point}。"
        )

    if "几组几个" in combined_text:
        return (
            "诊断报告提示你还需要练习“几组几个”的表达，"
            f"这道题可以帮助你先说清组数，再说清每组数量。"
        )

    return (
        f"你刚完成了“{current_knowledge_point}”相关讲题，"
        f"下一步推荐练习“{recommended_knowledge_point}”，让讲解从会做题继续走向会迁移。"
    )


def _build_focus(task):
    knowledge_point = task.get("knowledge_point")

    if knowledge_point == "几组几个":
        return [
            "先说清楚有几组",
            "再说清楚每组有几个",
            "最后再列乘法算式",
        ]

    if knowledge_point == "乘法和加法的区别":
        return [
            "先判断是不是相同加数重复相加",
            "说明为什么不能看到两个数就相乘",
            "用题目情境解释该用加法还是乘法",
        ]

    if knowledge_point == "乘法交换律在情境中的区别":
        return [
            "先说清楚组数和每组数量",
            "比较两个算式的故事含义",
            "说明结果相同不代表情境完全一样",
        ]

    return [
        "先读清题目里的数量关系",
        "说明每个数字表示什么",
        "再用简单语言讲出列式理由",
    ]
