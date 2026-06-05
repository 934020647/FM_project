from services.task_service import find_task


SUPPORTED_STAGES = {"explain", "follow_up", "restate", "complete"}


def build_mock_chat_reply(task_id, messages, stage):
    task = find_task(task_id)
    if task is None:
        return None

    if stage not in SUPPORTED_STAGES:
        raise ValueError(f"Unsupported stage: {stage}")

    if not messages:
        return {
            "reply": "我还没有听到你的讲解呢。你可以先用自己的话告诉我，这道题为什么这样算吗？",
            "next_stage": stage,
            "progress": _progress_for_stage(stage),
            "status": "mock",
        }

    if stage == "explain":
        return {
            "reply": _build_follow_up_question(task),
            "next_stage": "follow_up",
            "progress": 45,
            "status": "mock",
        }

    if stage == "follow_up":
        return {
            "reply": _build_restatement(task),
            "next_stage": "restate",
            "progress": 80,
            "status": "mock",
        }

    if stage == "restate":
        return {
            "reply": _build_completion_reply(task),
            "next_stage": "complete",
            "progress": 100,
            "status": "mock",
        }

    return {
        "reply": "这道题的 mock 讲题闭环已经完成啦。",
        "next_stage": "complete",
        "progress": 100,
        "status": "mock",
    }


def _build_follow_up_question(task):
    misconceptions = task.get("misconceptions", [])
    if not misconceptions:
        return "我好像懂了一点。你能再讲讲这道题最关键的地方是什么吗？"

    misconception_type = misconceptions[0].get("type", "这个误区")
    key_concept = task.get("key_concepts", ["关键概念"])[0]
    return (
        f"我好像懂了一点。可是我刚才有“{misconception_type}”的问题。"
        f"你能结合“{key_concept}”，再讲简单一点吗？"
    )


def _build_restatement(task):
    concepts = task.get("key_concepts", [])
    first = concepts[0] if len(concepts) > 0 else "题目里的数量"
    second = concepts[1] if len(concepts) > 1 else "每组数量"
    third = concepts[2] if len(concepts) > 2 else task.get("knowledge_point", "关键概念")
    answer = task.get("answer", "")

    answer_text = f"，最后得到{answer}" if answer else ""
    return (
        f"我试着说一遍：要先看清楚“{first}”，再看“{second}”，"
        f"所以这道题的关键是“{third}”{answer_text}。这样说对吗？"
    )


def _build_completion_reply(task):
    knowledge_point = task.get("knowledge_point", "这个知识点")
    teaching_goal = task.get("teaching_goal", "要看清题目的意思")
    return (
        f"谢谢你，我学会啦！我知道这题要抓住“{knowledge_point}”。"
        f"{teaching_goal} 我下次会先看清楚题目里的关系，再决定怎么列式。"
    )


def _progress_for_stage(stage):
    progress_map = {
        "explain": 20,
        "follow_up": 45,
        "restate": 80,
        "complete": 100,
    }
    return progress_map.get(stage, 20)
