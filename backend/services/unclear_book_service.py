_UNCLEAR_BOOK = []


def add_records_from_report(report):
    for reason in report.get("unclear_points", []):
        add_record(
            task_id=report["task_id"],
            title=report["title"],
            knowledge_point=report["knowledge_point"],
            reason=reason,
            suggestion=report["next_suggestion"],
        )


def add_record(task_id, title, knowledge_point, reason, suggestion):
    if any(
        item["task_id"] == task_id and item["reason"] == reason
        for item in _UNCLEAR_BOOK
    ):
        return

    _UNCLEAR_BOOK.append(
        {
            "id": f"unclear_{task_id}_{len(_UNCLEAR_BOOK) + 1:03d}",
            "task_id": task_id,
            "title": title,
            "knowledge_point": knowledge_point,
            "reason": reason,
            "suggestion": suggestion,
            "created_at": "mock",
        }
    )


def get_unclear_book():
    return list(_UNCLEAR_BOOK)


def clear_unclear_book():
    _UNCLEAR_BOOK.clear()
