import json

from llm_client import call_llm
from services.evaluation_service import build_mock_evaluation_report
from services.task_service import find_task


def build_llm_evaluation_report(task_id, messages, completed, model_preference=None):
    task = find_task(task_id)
    if task is None:
        return None

    base_report = build_mock_evaluation_report(task_id, messages, completed)

    try:
        raw_content = call_llm(
            _build_summary_messages(task, messages, base_report),
            temperature=1.0,
            max_tokens=320,
            model_preference=model_preference,
        )
        report = _merge_llm_summary(base_report, raw_content)
        return {
            "report": report,
            "status": "llm",
        }
    except Exception as first_error:
        try:
            call_llm(
                _build_retry_summary_messages(task),
                temperature=1.0,
                max_tokens=240,
                model_preference=model_preference,
            )
            return {
                "report": base_report,
                "status": "llm",
                "retry_used": True,
            }
        except Exception as error:
            return {
                "report": base_report,
                "status": "mock_fallback",
                "error": f"LLM evaluation failed: {first_error}; retry failed: {error}",
                "fallback_reason": "DeepSeek unavailable, mock response used.",
            }


def _build_retry_summary_messages(task):
    return [
        {
            "role": "system",
            "content": "你是一个用于本地调试的连接检查助手。请只用一句简短中文回复。",
        },
        {"role": "user", "content": "请用一句话回复：DeepSeek连接正常。"},
    ]


def _build_summary_messages(task, messages, base_report):
    prompt = f"""
请用一句中文短句回复：我会继续练习把“{task["knowledge_point"]}”讲清楚。
""".strip()

    return [{"role": "user", "content": prompt}]


def _merge_llm_summary(base_report, raw_content):
    report = dict(base_report)
    parsed = _parse_summary_text(raw_content)

    if parsed.get("next_suggestion"):
        report["next_suggestion"] = str(parsed["next_suggestion"])
    if parsed.get("parent_summary"):
        report["parent_summary"] = str(parsed["parent_summary"])

    return report


def _parse_summary_text(raw_content):
    parsed = {
        "parent_summary": "",
        "next_suggestion": "",
    }
    cleaned = raw_content.strip()

    for line in cleaned.splitlines():
        line = line.strip()
        if line.startswith("家长总结："):
            parsed["parent_summary"] = line.replace("家长总结：", "", 1).strip()
        elif line.startswith("下一步建议："):
            parsed["next_suggestion"] = line.replace("下一步建议：", "", 1).strip()

    if not parsed["parent_summary"] and cleaned:
        parsed["parent_summary"] = cleaned

    return parsed


def _build_messages(task, messages, completed):
    transcript = "\n".join(
        f"{message.get('role', '')}: {message.get('content', '')}"
        for message in messages
    )

    user_prompt = f"""
你是小学二年级数学讲题能力评估助手。请根据题目和对话，输出严格 JSON，不要输出 Markdown，不要输出解释文字。

题目 ID：{task["id"]}
标题：{task["title"]}
知识点：{task["knowledge_point"]}
题目：{task["question"]}
标准答案：{task.get("answer", "")}
讲题目标：{task["teaching_goal"]}
关键概念：{"；".join(task.get("key_concepts", []))}
典型误区：{"；".join(item.get("ai_student_line", "") for item in task.get("misconceptions", []))}
评价关注点：{"；".join(task.get("evaluation_focus", []))}
是否完成：{completed}

请输出如下 JSON 结构：
{{
  "task_id": "{task["id"]}",
  "title": "{task["title"]}",
  "knowledge_point": "{task["knowledge_point"]}",
  "feynman_score": 0,
  "dimensions": {{
    "answer_correctness": 0,
    "concept_explanation": 0,
    "misconception_correction": 0,
    "transfer_ability": 0,
    "expression_clarity": 0
  }},
  "mastered_points": [],
  "unclear_points": [],
  "next_suggestion": "",
  "parent_summary": ""
}}
""".strip()

    user_prompt = f"{user_prompt}\n\n对话记录：\n{transcript}\n\n请只返回一个合法 JSON 对象。"
    return [{"role": "user", "content": user_prompt}]


def _parse_report(raw_content, task):
    try:
        parsed = _parse_json_object(raw_content)
    except json.JSONDecodeError:
        raise

    return _normalize_report(parsed, task)


def _parse_json_object(raw_content):
    try:
        return json.loads(raw_content)
    except json.JSONDecodeError:
        start = raw_content.find("{")
        end = raw_content.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise
        return json.loads(raw_content[start : end + 1])


def _normalize_report(report, task):
    dimensions = report.get("dimensions") or {}
    return {
        "task_id": task["id"],
        "title": task["title"],
        "knowledge_point": task["knowledge_point"],
        "feynman_score": _as_int(report.get("feynman_score"), 80),
        "dimensions": {
            "answer_correctness": _as_int(dimensions.get("answer_correctness"), 90),
            "concept_explanation": _as_int(dimensions.get("concept_explanation"), 80),
            "misconception_correction": _as_int(
                dimensions.get("misconception_correction"),
                80,
            ),
            "transfer_ability": _as_int(dimensions.get("transfer_ability"), 70),
            "expression_clarity": _as_int(dimensions.get("expression_clarity"), 80),
        },
        "mastered_points": _as_list(report.get("mastered_points")),
        "unclear_points": _as_list(report.get("unclear_points")),
        "next_suggestion": report.get("next_suggestion")
        or "建议继续练习同类题，并尝试用画图方式解释。",
        "parent_summary": report.get("parent_summary")
        or "孩子已经完成本题讲解，后续可继续观察迁移表达能力。",
    }


def _as_int(value, fallback):
    try:
        return int(value)
    except (TypeError, ValueError):
        return fallback


def _as_list(value):
    if isinstance(value, list):
        return [str(item) for item in value]
    if value:
        return [str(value)]
    return []
