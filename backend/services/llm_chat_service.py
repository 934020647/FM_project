import re

from llm_client import call_llm, call_llm_debug, load_llm_config, resolve_model_name
from services.task_service import find_task


SUPPORTED_STAGES = {"explain", "follow_up", "restate", "complete"}
LOW_QUALITY = {"empty", "off_topic", "too_short", "answer_only", "confused"}
PROMPT_VARIANTS = {"plain", "doudou_simple", "doudou_structured"}
CHAT_MAX_TOKENS = 800
CHAT_PROMPT_VARIANT = "few_shot_doudou_v1"
HISTORY_AWARE_PROMPT_VARIANT = "history_aware_doudou_v1"
MAX_HISTORY_TURNS = 8


def build_llm_chat_reply(task_id, messages, stage, action="send_message", model_preference=None):
    task = find_task(task_id)
    if task is None:
        return None
    if stage not in SUPPORTED_STAGES:
        raise ValueError(f"Unsupported chat stage: {stage}")

    latest_input = (
        _combined_user_explanations(messages, ignore_confirmation=True)
        if action == "confirm_learned"
        else _latest_user_explanation(messages)
    )
    user_message_count = sum(1 for message in messages if message.get("role") == "student_teacher")
    classification_input = (
        _combined_user_explanations(messages, ignore_confirmation=True)
        if action == "confirm_learned" or stage in {"follow_up", "restate"} or user_message_count > 1
        else latest_input
    )
    classification = classify_user_explanation(classification_input, task)
    decision = _decide_next_step(
        task=task,
        stage=stage,
        classification=classification,
        messages=messages,
        action=action,
    )

    prompt_variant = _prompt_variant_for_quality(classification["quality"])
    history_context = _build_history_context(messages)

    if _should_use_rule_response(classification, decision):
        return _rule_response(task, decision, classification, model_preference=model_preference)

    prompt_messages = _build_messages(task, latest_input, classification, decision, messages, history_context)

    try:
        llm_result = _call_chat_llm_debug(
            prompt_messages,
            max_tokens=CHAT_MAX_TOKENS,
            model_preference=model_preference,
        )
        cleaned_reply = _clean_reply(llm_result["content"])
        similar_retry_used = False
        if is_too_similar_to_recent_ai(cleaned_reply, messages):
            retry_messages = _build_similarity_retry_messages(
                task, latest_input, classification, decision, messages, history_context, cleaned_reply
            )
            try:
                retry_result = _call_chat_llm_debug(
                    retry_messages,
                    max_tokens=CHAT_MAX_TOKENS,
                    model_preference=model_preference,
                )
                llm_result = retry_result
                prompt_messages = retry_messages
                cleaned_reply = _clean_reply(retry_result["content"])
                similar_retry_used = True
            except Exception:
                similar_retry_used = False
        repair_result = _repair_reply_for_goal(cleaned_reply, task, classification, decision)
        return _llm_response(
            reply=repair_result["reply"],
            decision=decision,
            classification=classification,
            prompt_messages=prompt_messages,
            retry_used=False,
            llm_trace=_build_llm_trace(
                llm_result=llm_result,
                repair_result=repair_result,
                retry_used=False,
                prompt_variant=prompt_variant,
                prompt_messages=prompt_messages,
                history_context=history_context,
                similar_retry_used=similar_retry_used,
                model_preference=model_preference,
            ),
        )
    except Exception as first_error:
        if not _is_empty_content_error(first_error):
            return _fallback_response(
                task=task,
                decision=decision,
                classification=classification,
                error=first_error,
                prompt_messages=prompt_messages,
                retry_used=False,
                raw_content_empty=False,
                model_preference=model_preference,
            )

        retry_messages = _build_retry_messages(task, latest_input, classification, decision)
        try:
            retry_result = _call_chat_llm_debug(
                retry_messages,
                max_tokens=CHAT_MAX_TOKENS,
                model_preference=model_preference,
            )
            cleaned_reply = _clean_reply(retry_result["content"])
            repair_result = _repair_reply_for_goal(cleaned_reply, task, classification, decision)
            return _llm_response(
                reply=repair_result["reply"],
                decision=decision,
                classification=classification,
                prompt_messages=retry_messages,
                retry_used=True,
                llm_trace=_build_llm_trace(
                    llm_result=retry_result,
                    repair_result=repair_result,
                    retry_used=True,
                    prompt_variant=prompt_variant,
                    prompt_messages=retry_messages,
                    history_context=history_context,
                    similar_retry_used=False,
                    model_preference=model_preference,
                ),
            )
        except Exception as retry_error:
            return _fallback_response(
                task=task,
                decision=decision,
                classification=classification,
                error=retry_error,
                prompt_messages=retry_messages,
                retry_used=True,
                raw_content_empty=_is_empty_content_error(retry_error),
                model_preference=model_preference,
            )


def build_llm_chat_debug_reply(message):
    task = {
        "question": "小明有3盒彩笔，每盒4支，一共有多少支彩笔？",
        "teaching_goal": "理解乘法表示几个相同加数相加。",
        "knowledge_point": "乘法的意义",
        "answer": "12",
        "key_concepts": ["每盒4支", "一共有3盒", "3个4相加", "乘法表示重复加法"],
        "misconceptions": [
            {
                "type": "加法误用",
                "ai_student_line": "我觉得是3+4=7，因为题目里有3和4。这样对吗？",
            }
        ],
    }
    messages = [{"role": "student_teacher", "content": message}]
    stage = "explain"
    classification = classify_user_explanation(message, task)
    decision = _decide_next_step(task, stage, classification, messages, "send_message")
    prompt_variant = _prompt_variant_for_quality(classification["quality"])
    history_context = _build_history_context(messages)
    prompt_messages = _build_messages(task, message, classification, decision, messages, history_context)

    try:
        llm_result = _call_chat_llm_debug(prompt_messages, max_tokens=CHAT_MAX_TOKENS)
        cleaned_reply = _clean_reply(llm_result["content"])
        repair_result = _repair_reply_for_goal(cleaned_reply, task, classification, decision)
        return {
            "status": "llm",
            "reply": repair_result["reply"],
            "retry_used": False,
            "llm_trace": _build_llm_trace(llm_result, repair_result, False, prompt_variant, prompt_messages, history_context, False),
            "debug": _build_debug(
                decision, classification, prompt_messages, repair_result["reply"], False, False
            ),
        }
    except Exception as first_error:
        if not _is_empty_content_error(first_error):
            return {
                "status": "error",
                "reply": "",
                "error": str(first_error),
                "debug": _build_debug(
                    decision, classification, prompt_messages, "", False, False
                ),
            }

        retry_messages = _build_retry_messages(task, message, classification, decision)
        try:
            retry_result = _call_chat_llm_debug(retry_messages, max_tokens=CHAT_MAX_TOKENS)
            cleaned_reply = _clean_reply(retry_result["content"])
            repair_result = _repair_reply_for_goal(cleaned_reply, task, classification, decision)
            return {
                "status": "llm",
                "reply": repair_result["reply"],
                "retry_used": True,
                "llm_trace": _build_llm_trace(retry_result, repair_result, True, prompt_variant, retry_messages, history_context, False),
                "debug": _build_debug(
                    decision, classification, retry_messages, repair_result["reply"], True, False
                ),
            }
        except Exception as retry_error:
            return {
                "status": "error",
                "reply": "",
                "error": str(retry_error),
                "debug": _build_debug(
                    decision,
                    classification,
                    retry_messages,
                    "",
                    True,
                    _is_empty_content_error(retry_error),
                ),
            }


def build_chat_probe_reply(message):
    prompt_messages = [
        {
            "role": "system",
            "content": "你叫豆豆，是小学二年级学生。请只输出一句完整中文短句。",
        },
        {
            "role": "user",
            "content": f"小老师刚才说：{message}\n请用豆豆的语气问一个很短的问题。",
        },
    ]
    return _debug_probe_response(
        prompt_messages=prompt_messages,
        variant="chat_probe",
        max_tokens=CHAT_MAX_TOKENS,
    )


def build_chat_prompt_test_reply(message, variant="plain"):
    if variant not in PROMPT_VARIANTS:
        raise ValueError(f"Unsupported prompt variant: {variant}")

    prompt_messages = build_prompt_variant_messages(message, variant)
    return _debug_probe_response(
        prompt_messages=prompt_messages,
        variant=variant,
        max_tokens=CHAT_MAX_TOKENS,
    )


def build_prompt_variant_messages(message, variant):
    if variant == "plain":
        return [
            {
                "role": "user",
                "content": f"Please reply to this child with one short Chinese sentence: {message}",
            }
        ]

    if variant == "doudou_simple":
        return [
            {
                "role": "system",
                "content": "You are Doudou, a second-grade student. Reply in one short Chinese sentence.",
            },
            {
                "role": "user",
                "content": f"The child teacher said: {message}. Ask one helpful short question.",
            },
        ]

    return [
        {
            "role": "system",
            "content": (
                "你叫豆豆，是小学二年级学生。只输出一句完整中文。"
                "不要输出分析、JSON 或标签。"
            ),
        },
        {
            "role": "user",
            "content": (
                "题目：小明有3盒彩笔，每盒4支，一共有多少支彩笔？\n"
                f"小老师刚才说：{message}\n"
                "请用豆豆的语气问一个很短的问题。"
            ),
        },
    ]


def classify_user_explanation(text, task=None):
    raw_text = text or ""
    normalized = _normalize(raw_text)
    signals = _collect_signals(normalized, task or {})
    concept_state = _build_concept_state(normalized, task or {}, signals)

    if not normalized:
        return _classification("empty", "User did not provide an explanation.", signals, concept_state)
    if _looks_off_topic(normalized):
        return _classification(
            "off_topic",
            "User expressed confusion or gave an unrelated response.",
            signals,
            concept_state,
        )
    if _has_confused_equation(normalized):
        return _classification(
            "confused",
            "User used an incorrect equation or confused addition with multiplication.",
            signals,
            concept_state,
        )
    if _is_answer_only(normalized, task or {}, signals):
        return _classification(
            "answer_only",
            "User gave the answer but did not explain the method.",
            signals,
            concept_state,
        )
    if (
        len(normalized) <= 8
        and not concept_state["repeated_addition_given"]
        and not concept_state["groups_identified"]
    ) or normalized in {"用乘法", "乘法", "加起来", "直接乘"}:
        return _classification(
            "too_short",
            "User response is too short to teach Doudou the method.",
            signals,
            concept_state,
        )

    if _is_good_explanation(signals, concept_state):
        return _classification(
            "good",
            "User mentioned groups, each amount, and repeated addition or multiplication meaning.",
            signals,
            concept_state,
        )
    if signals:
        return _classification(
            "partial",
            "User mentioned part of the story but has not fully explained the method.",
            signals,
            concept_state,
        )

    return _classification(
        "off_topic",
        "User response does not connect clearly to the problem.",
        signals,
        concept_state,
    )


def _classification(quality, reason, signals, concept_state):
    return {
        "quality": quality,
        "reason": reason,
        "signals": signals,
        "concept_state": concept_state,
    }


def select_question_goal(task: dict, concept_state: dict, quality: str, stage: str, messages: list[dict]) -> dict:
    if quality in {"empty", "off_topic", "too_short", "confused"}:
        return _goal(
            goal_type="gentle_restart",
            goal_text="没关系，先降低难度，引导用户找题目里的数量关系。",
            expected_child_action="用户能重新回到题目，先说清有几组或每组有几个。",
            next_stage=stage if stage != "complete" else "explain",
            progress=_quality_progress(quality),
            should_acknowledge=[],
            avoid_asking=[],
        )

    if quality == "answer_only":
        return _goal(
            goal_type="answer_explanation",
            goal_text="先承认听到了答案，再追问为什么是这个答案，不能说已经学会。",
            expected_child_action="用户能解释计算方法，而不是只给出答案。",
            next_stage="explain",
            progress=30,
            should_acknowledge=["answer_given"],
            avoid_asking=["学会了", "标准答案"],
        )

    if concept_state.get("variant_transfer_checked"):
        return _goal(
            goal_type="doudou_restate",
            goal_text=_build_restate_goal_text(task),
            expected_child_action="用户确认豆豆复述是否正确，必要时继续纠正。",
            next_stage="restate",
            progress=85 if stage == "follow_up" else 80,
            should_acknowledge=["variant_transfer_checked", "repeated_addition_given"],
            avoid_asking=["为什么", "能不能写成重复加法"],
        )

    if concept_state.get("groups_identified") and concept_state.get("each_group_identified") and concept_state.get("repeated_addition_given"):
        if concept_state.get("multiplication_meaning_explained") or quality == "good":
            return _goal(
                goal_type="variant_transfer",
                goal_text=_build_variant_goal_text(task),
                expected_child_action="用户能说明数字交换后结果可能相同，但故事里的组数和每组数量不同。",
                next_stage="follow_up",
                progress=75 if stage == "explain" else 80,
                should_acknowledge=["groups_identified", "each_group_identified", "repeated_addition_given"],
                avoid_asking=["能不能写成重复加法", "写成重复加法吗"],
            )
        return _goal(
            goal_type="misconception_check",
            goal_text="先承认已经听懂重复加法，再追问为什么不能直接把题目里的两个数相加。",
            expected_child_action="用户能解释两个数字分别表示组数和每组数量，不能随便相加。",
            next_stage="follow_up",
            progress=65 if stage == "explain" else 75,
            should_acknowledge=["repeated_addition_given"],
            avoid_asking=["能不能写成重复加法", "写成重复加法吗", "几个相同的数相加吗"],
        )

    if concept_state.get("repeated_addition_given"):
        return _goal(
            goal_type="misconception_check",
            goal_text="先承认4+4+4已经听懂，再追问为什么不能直接算3+4。",
            expected_child_action="用户能解释3表示盒数，4表示每盒数量，不能直接相加。",
            next_stage="follow_up",
            progress=65,
            should_acknowledge=["repeated_addition_given"],
            avoid_asking=["能不能写成重复加法", "写成重复加法吗", "几个相同的数相加吗"],
        )

    if concept_state.get("groups_identified") and concept_state.get("each_group_identified"):
        return _goal(
            goal_type="repeated_addition_check",
            goal_text="先承认已经听懂有几组和每组几个，再请用户把它说成几个相同的数相加。",
            expected_child_action="用户能说出3个4或4+4+4这样的重复加法。",
            next_stage="explain",
            progress=50,
            should_acknowledge=["groups_identified", "each_group_identified"],
            avoid_asking=[],
        )

    return _goal(
        goal_type="quantity_identification",
        goal_text="引导用户先说清题目里有几组或几盒，以及每组有几个。",
        expected_child_action="用户能找出组数和每组数量。",
        next_stage="explain",
        progress=45,
        should_acknowledge=[],
        avoid_asking=[],
    )


def _goal(
    goal_type,
    goal_text,
    expected_child_action,
    next_stage,
    progress,
    should_acknowledge,
    avoid_asking,
):
    return {
        "goal_type": goal_type,
        "goal_text": goal_text,
        "expected_child_action": expected_child_action,
        "next_stage": next_stage,
        "progress": progress,
        "should_acknowledge": should_acknowledge,
        "avoid_asking": avoid_asking,
    }


def _build_variant_goal_text(task):
    question = task.get("question", "")
    if "3盒" in question and "每盒4" in question:
        return "先承认原题是3盒、每盒4支，再追问如果换成4盒、每盒3支，和原来的故事是不是一样。"
    if "4排" in question and "每排5" in question:
        return "先承认4排、每排5人已经听懂，再追问如果换成5排、每排4人，故事是不是一样。"
    return "先承认用户讲清了几组几个，再追问如果交换组数和每组数量，故事是不是一样。"


def _build_restate_goal_text(task):
    question = task.get("question", "")
    if "3盒" in question and "每盒4" in question:
        return "让豆豆复述：原题是3盒，每盒4支，所以是3个4。最后请用户确认这样说对不对。"
    if "4排" in question and "每排5" in question:
        return "让豆豆复述：有4排，每排5人，所以是4个5。最后请用户确认这样说对不对。"
    return "让豆豆复述自己听懂的组数、每组数量和计算方法，并请用户确认是否说对。"


def _normalize(text):
    normalized = str(text).strip().lower()
    replacements = {
        "＋": "+",
        "x": "×",
        "*": "×",
        "三": "3",
        "四": "4",
        "十二": "12",
    }
    for source, target in replacements.items():
        normalized = normalized.replace(source, target)
    return re.sub(r"\s+", "", normalized)


def _collect_signals(text, task):
    signals = []
    if not text:
        return signals

    answer = str(task.get("answer", "")).strip()
    if answer and answer in text:
        signals.append("mentions_answer")
    if any(token in text for token in ["每", "每盒", "每排", "每组", "每个"]) or re.search(
        r"\d+组\d+个", text
    ):
        signals.append("mentions_each")
    if any(token in text for token in ["盒", "排", "组", "盘", "3个4", "4个3", "个4", "个3", "几组", "几个"]):
        signals.append("mentions_groups")
    if any(
        token in text
        for token in ["4+4+4", "4加4加4", "3+3+3+3", "3个4", "三个4", "相加", "重复加法", "几个几"]
    ):
        signals.append("mentions_repeated_addition")
    if any(token in text for token in ["×", "乘", "3×4", "4×3"]):
        signals.append("mentions_multiplication")
    if any(token in text for token in ["不是3+4", "不能3+4", "不是加", "不能直接加", "不是直接加"]):
        signals.append("corrects_addition_misuse")

    return signals


def _looks_off_topic(text):
    off_topic_phrases = [
        "你在说什么",
        "说什么",
        "不知道",
        "我不知道",
        "随便",
        "我不会",
        "不会",
        "啥",
        "什么鬼",
        "看不懂",
        "idon'tknow",
        "idontknow",
        "what are you talking about".replace(" ", ""),
        "whatever",
        "huh",
        "noidea",
    ]
    return any(phrase in text for phrase in off_topic_phrases)


def _has_confused_equation(text):
    if any(prefix in text for prefix in ["不是3+4", "不能3+4", "不是3加4", "不能3加4"]):
        return False

    confused_patterns = [
        r"3\+4(=|等于|是)12",
        r"3加4(=|等于|是)12",
        r"3\+4(=|等于|是)7",
        r"3加4(=|等于|是)7",
        r"因为3\+4",
        r"因为3加4",
    ]
    return any(re.search(pattern, text) for pattern in confused_patterns)


def _build_concept_state(text, task, signals):
    answer = str(task.get("answer", "")).strip()
    answer_given = bool(answer and answer in text)
    groups_identified = bool(
        re.search(r"3(盒|组|排|盘|个4)", text)
        or re.search(r"\d+(盒|组|排|盘)", text)
        or re.search(r"\d+个\d+", text)
        or "3个4" in text
        or "三个4" in text
        or "4+4+4" in text
        or "4加4加4" in text
        or "一共有3" in text
    )
    each_group_identified = bool(
        re.search(r"每(盒|组|排|个|盘)?4", text)
        or re.search(r"每(盒|组|排|个|盘)?\d+", text)
        or re.search(r"\d+个\d+", text)
        or "每盒4支" in text
        or "有4支" in text
        or "4支彩笔" in text
        or "3个4" in text
        or "三个4" in text
        or "4+4+4" in text
        or "4加4加4" in text
    )
    repeated_addition_given = bool(
        "4+4+4" in text
        or "4加4加4" in text
        or re.search(r"\d+个\d+", text)
        or "3个4" in text
        or "三个4" in text
        or "重复加法" in text
    )
    multiplication_meaning_explained = bool(
        repeated_addition_given
        and any(token in text for token in ["相加", "重复加法", "几个几", "相同"])
    )
    variant_transfer_checked = bool(
        ("3×4" in text and "4×3" in text)
        or ("3个4" in text and "4个3" in text)
        or ("故事" in text and any(token in text for token in ["不一样", "不同", "区别"]))
    )

    return {
        "answer_given": answer_given,
        "groups_identified": groups_identified,
        "each_group_identified": each_group_identified,
        "repeated_addition_given": repeated_addition_given,
        "multiplication_meaning_explained": multiplication_meaning_explained,
        "variant_transfer_checked": variant_transfer_checked,
    }


def _is_answer_only(text, task, signals):
    answer = str(task.get("answer", "")).strip()
    if not answer:
        return False

    answer_only_patterns = {
        answer,
        f"是{answer}",
        f"答案{answer}",
        f"答案是{answer}",
        f"等于{answer}",
        f"就是{answer}",
        f"一共{answer}",
        f"这题就是{answer}",
        f"结果是{answer}",
    }
    if text in answer_only_patterns:
        return True
    return "mentions_answer" in signals and len(signals) <= 1 and len(text) <= 12


def _is_good_explanation(signals, concept_state):
    signal_set = set(signals)
    has_group_story = (
        {"mentions_groups", "mentions_each"}.issubset(signal_set)
        or (
            concept_state["groups_identified"]
            and concept_state["each_group_identified"]
        )
    )
    has_method = bool(
        signal_set.intersection(
            {
                "mentions_repeated_addition",
                "mentions_multiplication",
                "corrects_addition_misuse",
            }
        )
        or concept_state["repeated_addition_given"]
    )
    return has_group_story and has_method and len(signal_set) >= 3


def _decide_next_step(task, stage, classification, messages, action):
    quality = classification["quality"]
    concept_state = classification["concept_state"]
    user_message_count = _user_message_count(messages)

    if action == "confirm_learned":
        if stage == "restate" and user_message_count >= 2 and quality in {"partial", "good"}:
            goal = _goal(
                goal_type="doudou_restate",
                goal_text="感谢小老师确认，简短说豆豆学会了，并说出一个关键点。",
                expected_child_action="本题闭环完成，用户可以生成报告。",
                next_stage="complete",
                progress=100,
                should_acknowledge=["variant_transfer_checked", "repeated_addition_given"],
                avoid_asking=[],
            )
            return _decision(
                stage,
                "complete",
                100,
                goal["goal_text"],
                action,
                goal,
            )
        goal = _goal(
            goal_type="gentle_restart",
            goal_text="告诉用户豆豆还想再听一个小步骤，请他先补充解释。",
            expected_child_action="用户继续讲清数量关系或重复加法。",
            next_stage="follow_up" if stage == "restate" else stage,
            progress=max(_progress_for_stage(stage), 45),
            should_acknowledge=[],
            avoid_asking=[],
        )
        return _decision(
            stage,
            goal["next_stage"],
            goal["progress"],
            goal["goal_text"],
            action,
            goal,
        )

    goal = select_question_goal(
        task=task,
        concept_state=concept_state,
        quality=quality,
        stage=stage,
        messages=messages,
    )
    return _decision(stage, goal["next_stage"], goal["progress"], goal["goal_text"], action, goal)


def _decision(stage, next_stage, progress, reply_goal, action, goal):
    return {
        "stage": stage,
        "next_stage": next_stage,
        "progress": progress,
        "reply_goal": reply_goal,
        "action": action,
        "goal": goal,
    }


def _reply_goal(quality, concept_state):
    if quality not in LOW_QUALITY:
        if not concept_state["groups_identified"]:
            return "引导用户先说清题目里有几组或几盒。"
        if not concept_state["each_group_identified"]:
            return "引导用户说清每组或每盒有几个。"
        if not concept_state["repeated_addition_given"]:
            return "请用户把题目写成几个相同的数相加。"
        if not concept_state["multiplication_meaning_explained"]:
            return "肯定重复加法已经讲出，追问为什么这不是把3和4直接相加。"
        if not concept_state["variant_transfer_checked"]:
            return "肯定用户讲清了重复加法，追问3个4和4个3在故事里是不是一样。"
        return "请豆豆复述自己听懂的关键步骤。"

    goals = {
        "empty": "提醒用户先讲题，并问题目里有几组或几盒。",
        "off_topic": "安慰用户，并引导他先找题目中的数量。",
        "too_short": "告诉用户只知道一句话还不够，请他解释为什么。",
        "answer_only": "说明答案听到了，但还想知道为什么不是直接相加。",
        "confused": "温和指出有点不对，并引导用户用重复加法想。",
        "partial": "肯定用户已经说出一部分，并追问能否写成重复加法。",
        "good": "肯定用户讲得更清楚，并提出一个变式追问。",
    }
    return goals.get(quality, "请用户继续用简单话解释。")


def _quality_progress(quality):
    progress = {
        "empty": 20,
        "off_topic": 20,
        "too_short": 25,
        "answer_only": 30,
        "confused": 30,
    }
    return progress.get(quality, 45)


def _progress_for_stage(stage):
    progress = {
        "explain": 20,
        "follow_up": 45,
        "restate": 80,
        "complete": 100,
    }
    return progress.get(stage, 20)


def _build_messages(task, latest_input, classification, decision, messages=None, history_context=None):
    return build_doudou_chat_prompt(task, latest_input, classification, decision, messages or [], history_context)


def build_doudou_chat_prompt(task, latest_input, classification, decision, messages=None, history_context=None):
    clear_items, missing_items = _concept_summary(classification["concept_state"])
    goal = decision["goal"]
    style_hint = _style_hint_for_goal(goal["goal_type"], _user_message_count([{"role": "student_teacher", "content": latest_input}]))
    avoid_text = "、".join(goal.get("avoid_asking") or ["没有"])
    quality_guidance = _low_quality_prompt_guidance(classification["quality"], task)
    history = history_context or _build_history_context(messages or [])
    feynman_stage = _feynman_stage_label(goal["goal_type"], decision["stage"])
    initial_misconception = _first_misconception(task)
    return [
        {
            "role": "user",
            "content": (
                "你叫豆豆，是一个小学二年级小朋友。你正在听用户教你数学。"
                "你要像真的小朋友一样说话：自然、短句、有点好奇、有礼貌。"
                "你不能直接把题完整讲完，也不能替用户讲题。"
                "你只能说豆豆下一句话，1到2句，必须是完整中文句子。"
                "不要输出分析、标签或JSON。不要总用同一种句式。\n\n"
                "你要根据“对话历史”和“用户最新输入”回答，不要忘记前面已经说过什么。"
                "不要重复豆豆上一轮已经问过的问题。\n\n"
                "费曼学习法目标：1. 先让用户说出答案；2. 再让用户讲清为什么；"
                "3. 然后让用户纠正豆豆的误区；4. 最后让豆豆复述确认。\n\n"
                "几个参考风格，不要照抄：\n"
                "- 用户只说答案时：答案我听到啦，可是我还没学会方法。你能告诉我为什么吗？\n"
                "- 用户说出重复加法时：我听懂这一步啦，是把同一个数加了几次。那为什么不是直接把两个数字相加呢？\n"
                "- 用户说不知道时：没关系，我们一步一步来。你先帮我找一找题目里的一个数字吧。\n"
                "- 用户解释了数字含义时：我懂一点啦！那是不是要看“有几组”和“每组几个”？\n\n"
                f"当前题目：{task.get('question', '')}\n"
                f"豆豆最初误区：{initial_misconception}\n"
                f"讲题目标：{task.get('teaching_goal', '')}\n"
                f"用户已经讲清：{clear_items}\n"
                f"用户还没讲清：{missing_items}\n"
                f"当前费曼阶段：{feynman_stage}\n"
                f"当前追问目标：{goal['goal_text']}\n"
                f"输入质量提示：{quality_guidance}\n"
                f"禁止重复问：{avoid_text}\n"
                f"表达变化提示：{style_hint}\n"
                f"{history['text']}\n"
                f"用户最新输入：{latest_input or '还没有开始讲。'}\n"
                "只输出豆豆下一句话。"
            ),
        }
    ]


def _build_structured_messages(task, latest_input, classification, decision):
    clear_items, missing_items = _concept_summary(classification["concept_state"])
    return [
        {
            "role": "system",
            "content": (
                "你叫豆豆，是小学二年级学生。你正在听用户教你一道数学题。"
                "系统已经判断了用户讲清了哪些点，你只需要根据下一步目标说一句自然的话。"
                "不要直接给标准答案。不要重复问用户已经讲过的内容。"
                "每次回复1到2句，必须是完整中文句子。"
                "只输出豆豆要说的话，不要输出分析，不要输出JSON，不要输出标签。"
            ),
        },
        {
            "role": "user",
            "content": (
                f"题目：{task.get('question', '')}\n"
                f"用户刚才说：{latest_input or '用户还没有开始讲。'}\n"
                f"用户已经讲清：{clear_items}\n"
                f"用户还没讲清：{missing_items}\n"
                f"下一步目标：{decision['reply_goal']}"
            ),
        },
    ]


def _build_retry_messages(task, latest_input, classification, decision):
    draft_reply = _deterministic_reply(task, classification, decision)
    return [
        {
            "role": "user",
            "content": (
                "请直接输出下面这句话，可以略微更像二年级小朋友，但只能是一句完整中文："
                f"{draft_reply}"
            ),
        },
    ]


def _build_similarity_retry_messages(task, latest_input, classification, decision, messages, history_context, previous_reply):
    base_prompt = build_doudou_chat_prompt(task, latest_input, classification, decision, messages, history_context)[0]["content"]
    return [
        {
            "role": "user",
            "content": (
                f"{base_prompt}\n\n"
                f"你刚才的问题和上一轮太像了，请换一种说法，并基于用户最新输入继续问。"
                f"刚才相似的回复是：{previous_reply}\n"
                "仍然只输出豆豆下一句话。"
            ),
        }
    ]


def is_too_similar_to_recent_ai(reply: str, messages: list[dict]) -> bool:
    cleaned_reply = _light_clean_reply(reply)
    if not cleaned_reply:
        return False
    recent_ai = ""
    for message in reversed(messages):
        if message.get("role") == "ai_student":
            recent_ai = _light_clean_reply(message.get("content", ""))
            break
    if not recent_ai:
        return False
    if cleaned_reply == recent_ai:
        return True
    if len(cleaned_reply) >= 12 and len(recent_ai) >= 12 and cleaned_reply[:12] == recent_ai[:12]:
        return True
    fixed_phrases = [
        "没关系，我们慢慢来",
        "没关系，我们一步一步来",
        "你先帮我找一找",
        "答案我听到啦",
    ]
    return any(phrase in cleaned_reply and phrase in recent_ai for phrase in fixed_phrases)


def _first_misconception(task):
    misconceptions = task.get("misconceptions") or []
    if not misconceptions:
        return "我还没分清题目里的数量关系。"
    return misconceptions[0].get("ai_student_line", "我还没分清题目里的数量关系。")


def _concept_summary(concept_state):
    labels = {
        "answer_given": "答案",
        "groups_identified": "有几组",
        "each_group_identified": "每组有几个",
        "repeated_addition_given": "重复加法",
        "multiplication_meaning_explained": "乘法意义",
        "variant_transfer_checked": "变式区别",
    }
    clear_items = [label for key, label in labels.items() if concept_state.get(key)]
    missing_items = [label for key, label in labels.items() if not concept_state.get(key)]
    clear_text = "、".join(clear_items) if clear_items else "暂时没有"
    missing_text = "、".join(missing_items) if missing_items else "没有"
    return clear_text, missing_text


def build_compact_dialogue_context(messages: list[dict], max_turns: int = MAX_HISTORY_TURNS) -> str:
    entries = []
    for message in messages:
        role = message.get("role")
        if role not in {"ai_student", "student_teacher", "user"}:
            continue
        content = " ".join(str(message.get("content", "")).strip().split())
        if not content:
            continue
        speaker = "豆豆" if role == "ai_student" else "用户"
        if len(content) > 90:
            content = f"{content[:90]}..."
        entries.append(f"{speaker}：{content}")

    entries = entries[-max_turns:]
    if not entries:
        return "对话历史：暂无。"
    return "对话历史：\n" + "\n".join(entries)


def _build_history_context(messages):
    text = build_compact_dialogue_context(messages, MAX_HISTORY_TURNS)
    turns = 0 if text == "对话历史：暂无。" else max(0, len(text.splitlines()) - 1)
    return {
        "text": text,
        "turns": turns,
        "chars": len(text),
        "used": turns > 0,
    }


def _feynman_stage_label(goal_type, stage):
    if goal_type in {"quantity_identification", "answer_explanation"}:
        return "Answer / 先说出答案和数量"
    if goal_type in {"repeated_addition_check", "misconception_check"}:
        return "Reason / 讲清为什么"
    if goal_type == "variant_transfer":
        return "Error-correction / 纠正误区和迁移"
    if goal_type == "doudou_restate" or stage == "restate":
        return "Restate / 豆豆复述确认"
    return "Reason / 重新找回题目关系"


def _style_hint_for_goal(goal_type, message_count):
    hints = {
        "quantity_identification": [
            "先说自己还想找数量，再问一个很小的问题",
            "用“我先找一找”开头",
        ],
        "repeated_addition_check": [
            "先肯定数量关系，再问能不能说成相同数相加",
            "用“那我能不能这样想”开头",
        ],
        "misconception_check": [
            "先说自己哪里懂了，再问为什么不是3+4",
            "用“我好像明白啦”开头",
        ],
        "variant_transfer": [
            "先肯定，再问一个换一换的小问题",
            "用“我还有点好奇”开头",
        ],
        "doudou_restate": [
            "用“我试着说一遍”开头",
            "像小朋友复述给小老师听",
        ],
        "gentle_restart": [
            "先安慰，再降低难度",
            "用“没关系”开头",
        ],
        "answer_explanation": [
            "先说听到答案，再问方法",
            "用“答案我听到啦”开头",
        ],
    }
    options = hints.get(goal_type, ["先肯定，再问一个小问题"])
    return options[message_count % len(options)]


def _prompt_variant_for_quality(quality):
    if quality == "empty":
        return "rule_empty_fallback"
    return HISTORY_AWARE_PROMPT_VARIANT


def _low_quality_prompt_guidance(quality, task):
    question = task.get("question", "")
    if quality == "too_short":
        return (
            "用户刚才只说了很短的话，没有真正讲题。豆豆要温和地请用户先找题目里的一个数量，"
            "比如有几组或每组有几个。不要批评用户，不要直接给答案。"
        )
    if quality == "answer_only":
        answer = task.get("answer", "")
        return (
            f"用户只说了答案{answer or ''}，没有说明方法。豆豆要告诉用户答案听到了，"
            "但还想知道为什么和怎么算。不能说已经学会。"
        )
    if quality == "off_topic":
        return (
            "用户有点困惑或没有回到题目。豆豆要安慰用户，并把问题降低难度，"
            f"引导用户先看题目中的数量。题目是：{question}"
        )
    if quality == "confused":
        return (
            "用户说法有点混乱。豆豆要温和提醒哪里不对，例如3+4不是12，"
            "再引导用户想想每组有几个或可以怎么重复相加。不要直接讲完整答案。"
        )
    if quality == "empty":
        return "用户还没有输入讲解；如果调用模型，要温和提醒用户先说一点点。"
    return "用户正在讲题，豆豆按当前追问目标自然回应。"


def _latest_user_explanation(messages, ignore_confirmation=False):
    confirmation_phrases = {"你学会了", "豆豆学会了", "学会了", "doudoulearnedit"}
    fallback = ""
    for message in reversed(messages):
        if message.get("role") in {"student_teacher", "user"}:
            content = str(message.get("content", "")).strip()
            if not fallback:
                fallback = content
            if ignore_confirmation and _normalize(content) in confirmation_phrases:
                continue
            return content
    return fallback


def _combined_user_explanations(messages, ignore_confirmation=False):
    confirmation_phrases = {"你学会了", "豆豆学会了", "学会了", "doudoulearnedit"}
    parts = []
    for message in messages:
        if message.get("role") not in {"student_teacher", "user"}:
            continue
        content = str(message.get("content", "")).strip()
        if ignore_confirmation and _normalize(content) in confirmation_phrases:
            continue
        if content:
            parts.append(content)
    if parts:
        return " ".join(parts)
    return _latest_user_explanation(messages)


def _user_message_count(messages):
    return sum(1 for message in messages if message.get("role") in {"student_teacher", "user"})


def _call_chat_llm(prompt_messages, max_tokens, model_preference=None):
    return call_llm(
        prompt_messages,
        temperature=1.0,
        max_tokens=max_tokens,
        model_preference=model_preference,
    )


def _call_chat_llm_debug(prompt_messages, max_tokens, model_preference=None):
    result = call_llm_debug(
        prompt_messages,
        temperature=1.0,
        max_tokens=max_tokens,
        model_preference=model_preference,
    )
    if not result.get("ok"):
        raise ValueError(result.get("error") or "LLM call returned empty content.")
    return result


def _debug_probe_response(prompt_messages, variant, max_tokens):
    raw = call_llm_debug(
        prompt_messages,
        temperature=1.0,
        max_tokens=max_tokens,
    )
    reply = raw.get("content", "")
    return {
        "status": "llm" if raw.get("ok") else "error",
        "variant": variant,
        "reply": reply,
        "debug": {
            "model_name": raw.get("model") or load_llm_config().model_name,
            "message_count": len(prompt_messages),
            "prompt_chars": sum(len(message.get("content", "")) for message in prompt_messages),
            "content_length": raw.get("content_length", 0),
            "finish_reason": raw.get("finish_reason"),
            "usage": raw.get("usage", {}),
            "raw_has_choices": raw.get("raw_has_choices", False),
            "raw_choice_count": raw.get("raw_choice_count", 0),
            "raw_content_empty": not bool(reply),
            "error": raw.get("error"),
        },
    }


def _build_llm_trace(
    llm_result,
    repair_result,
    retry_used,
    prompt_variant,
    prompt_messages,
    history_context,
    similar_retry_used,
    model_preference=None,
):
    prompt_chars = sum(len(message.get("content", "")) for message in prompt_messages)
    return {
        "used_llm": True,
        "llm_raw_reply": llm_result.get("content", ""),
        "model_name": llm_result.get("model") or resolve_model_name(model_preference),
        "final_reply_source": repair_result["final_reply_source"],
        "repair_applied": repair_result["repair_applied"],
        "repair_reason": repair_result["repair_reason"],
        "fallback_used": False,
        "fallback_reason": None,
        "finish_reason": llm_result.get("finish_reason"),
        "content_length": llm_result.get("content_length", 0),
        "retry_used": retry_used,
        "prompt_variant": prompt_variant,
        "history_turns_used": history_context.get("turns", 0),
        "history_chars": history_context.get("chars", 0),
        "prompt_chars": prompt_chars,
        "used_history": bool(history_context.get("used")),
        "similar_reply_retry_used": bool(similar_retry_used),
    }


def _fallback_trace(fallback_reason, error, retry_used, prompt_variant, model_preference=None):
    return {
        "used_llm": False,
        "llm_raw_reply": "",
        "model_name": resolve_model_name(model_preference),
        "final_reply_source": "mock_fallback",
        "repair_applied": False,
        "repair_reason": None,
        "fallback_used": True,
        "fallback_reason": f"{fallback_reason} error={error}",
        "finish_reason": None,
        "content_length": 0,
        "retry_used": retry_used,
        "prompt_variant": prompt_variant,
        "history_turns_used": 0,
        "history_chars": 0,
        "prompt_chars": 0,
        "used_history": False,
        "similar_reply_retry_used": False,
    }


def _llm_response(reply, decision, classification, prompt_messages, retry_used, llm_trace):
    debug = _build_debug(
        decision=decision,
        classification=classification,
        prompt_messages=prompt_messages,
        reply=reply,
        retry_used=retry_used,
        raw_content_empty=False,
    )
    debug["model_name"] = llm_trace.get("model_name") or debug.get("model_name")
    return {
        "reply": reply,
        "next_stage": decision["next_stage"],
        "progress": decision["progress"],
        "status": "llm",
        "concept_state": classification["concept_state"],
        "goal_type": decision["goal"]["goal_type"],
        "goal_text": decision["goal"]["goal_text"],
        "current_learning_goal": _learning_goal_label(decision["goal"]),
        "retry_used": retry_used,
        "llm_trace": llm_trace,
        "debug": debug,
    }


def _fallback_response(
    task,
    decision,
    classification,
    error,
    prompt_messages,
    retry_used,
    raw_content_empty,
    model_preference=None,
):
    reply = _deterministic_reply(task, classification, decision)
    prompt_variant = _prompt_variant_for_quality(classification["quality"])
    return {
        "reply": reply,
        "next_stage": decision["next_stage"],
        "progress": decision["progress"],
        "status": "mock_fallback",
        "concept_state": classification["concept_state"],
        "goal_type": decision["goal"]["goal_type"],
        "goal_text": decision["goal"]["goal_text"],
        "current_learning_goal": _learning_goal_label(decision["goal"]),
        "error": f"LLM call failed: {error}",
        "fallback_reason": "DeepSeek unavailable after lightweight retry, rule-based Doudou response used.",
        "retry_used": retry_used,
        "llm_trace": _fallback_trace(
            fallback_reason="DeepSeek unavailable after lightweight retry, rule-based Doudou response used.",
            error=error,
            retry_used=retry_used,
            prompt_variant=prompt_variant,
            model_preference=model_preference,
        ),
        "debug": _build_debug(
            decision=decision,
            classification=classification,
            prompt_messages=prompt_messages,
            reply=reply,
            retry_used=retry_used,
            raw_content_empty=raw_content_empty,
        ),
    }


def _should_use_rule_response(classification, decision):
    return classification["quality"] == "empty"


def _rule_response(task, decision, classification, model_preference=None):
    reply = _deterministic_reply(task, classification, decision)
    return {
        "reply": reply,
        "next_stage": decision["next_stage"],
        "progress": decision["progress"],
        "status": "rule",
        "concept_state": classification["concept_state"],
        "goal_type": decision["goal"]["goal_type"],
        "goal_text": decision["goal"]["goal_text"],
        "current_learning_goal": _learning_goal_label(decision["goal"]),
        "fallback_reason": "Empty input handled by rule guidance before DeepSeek.",
        "retry_used": False,
        "llm_trace": {
            "used_llm": False,
            "llm_raw_reply": None,
            "model_name": resolve_model_name(model_preference),
            "final_reply_source": "rule_draft",
            "repair_applied": False,
            "repair_reason": None,
            "fallback_used": False,
            "fallback_reason": "Empty input; model was not called.",
            "finish_reason": None,
            "content_length": 0,
            "retry_used": False,
            "prompt_variant": "rule_empty_fallback",
            "history_turns_used": 0,
            "history_chars": 0,
            "prompt_chars": 0,
            "used_history": False,
            "similar_reply_retry_used": False,
        },
        "debug": _build_debug(
            decision=decision,
            classification=classification,
            prompt_messages=[],
            reply=reply,
            retry_used=False,
            raw_content_empty=False,
        ),
    }


def _deterministic_reply(task, classification, decision):
    quality = classification["quality"]
    first_concept = (task.get("key_concepts") or ["题目里的数量"])[0]
    goal = decision["goal"]
    goal_type = goal["goal_type"]

    if decision["action"] == "confirm_learned" and decision["next_stage"] != "complete":
        return "豆豆还想再听你讲一个小步骤，你能先告诉我题目里有几组、每组有几个吗？"
    if decision["next_stage"] == "complete":
        return f"谢谢你，我学会啦！我知道要先看清楚“{task.get('knowledge_point', '数量关系')}”，再决定怎么列式。"

    if goal_type == "gentle_restart":
        return f"没关系，我们慢慢来。你先帮我找一找，题目里说的是“{first_concept}”吗？"
    if goal_type == "answer_explanation":
        return "答案我听到啦，可是我还不知道方法。你能告诉我为什么是这个答案吗？"
    if goal_type == "quantity_identification":
        return f"我听懂一点啦，我们先找数量吧。题目里“{first_concept}”是什么意思呀？"
    if goal_type == "repeated_addition_check":
        return "我知道有几组、每组几个啦。那你能把它说成几个相同的数相加吗？"
    if goal_type == "misconception_check":
        return _misconception_draft(task)
    if goal_type == "variant_transfer":
        return _variant_draft(task)
    if goal_type == "doudou_restate":
        return _restate_draft(task)

    return "你能再用简单一点的话教我一步吗？"


def _misconception_draft(task):
    question = task.get("question", "")
    if "3盒" in question and "每盒4" in question:
        return "我明白4+4+4啦，是把4支彩笔加了3次。那为什么不能直接算3+4呢？"
    return "我明白你说的重复加法啦。那为什么不能把题目里的两个数直接相加呢？"


def _variant_draft(task):
    question = task.get("question", "")
    if "3盒" in question and "每盒4" in question:
        return "我懂啦！那如果变成4盒、每盒3支，和原来的故事一样吗？"
    if "4排" in question and "每排5" in question:
        return "我懂啦！那如果变成5排、每排4人，和原来的故事一样吗？"
    if "3个盘子" in question and "每个盘子放4" in question:
        return "我懂啦！那如果变成4个盘子、每盘3块，和原来的故事一样吗？"
    return "我懂啦！那如果交换组数和每组数量，和原来的故事一样吗？"


def _restate_draft(task):
    question = task.get("question", "")
    if "3盒" in question and "每盒4" in question:
        return "我试着说一遍：原题是3盒，每盒4支，所以是3个4。这样说对吗？"
    if "4排" in question and "每排5" in question:
        return "我试着说一遍：有4排，每排5人，所以是4个5。这样说对吗？"
    if "3个盘子" in question and "每个盘子放4" in question:
        return "我试着说一遍：有3个盘子，每盘4块，所以是3个4。这样说对吗？"
    return "我试着说一遍：要先看有几组，再看每组有几个，然后用几个相同的数相加。这样说对吗？"


def _repair_reply_for_goal(reply, task, classification, decision):
    cleaned_reply = _light_clean_reply(reply)
    goal_type = decision["goal"]["goal_type"]
    normalized = _normalize(cleaned_reply)
    draft = _deterministic_reply(task, classification, decision)

    severe_reason = _severe_reply_issue(cleaned_reply, task, classification, decision)
    if severe_reason:
        return {
            "reply": draft,
            "final_reply_source": "rule_draft",
            "repair_applied": True,
            "repair_reason": severe_reason,
        }

    repair_reasons = []
    final_reply = cleaned_reply

    if goal_type == "misconception_check":
        mentions_direct_addition = (
            "3+4" in normalized
            or "3加4" in normalized
            or (
                "3" in final_reply
                and "4" in final_reply
                and ("加在一起" in final_reply or "加起来" in final_reply or "加上" in final_reply or "相加" in final_reply)
            )
        )
        asks_misconception = mentions_direct_addition and (
            "为什么" in final_reply or "不能" in final_reply or "不对" in final_reply
        )
        if not asks_misconception:
            final_reply = _append_short_question(
                final_reply,
                "那为什么不能直接算3+4呢？",
            )
            repair_reasons.append("minor_missing_misconception_question")

    if goal_type == "variant_transfer":
        if (
            classification["concept_state"].get("groups_identified")
            and classification["concept_state"].get("each_group_identified")
            and not any(token in final_reply for token in ["明白", "听懂", "知道", "懂"])
        ):
            final_reply = _prepend_short_ack(final_reply, "我知道这两个数字的意思啦。")
            repair_reasons.append("minor_missing_acknowledgement")
        if not any(token in final_reply for token in ["如果", "换成", "一样", "不同", "不一样"]):
            final_reply = _append_short_question(final_reply, "那如果换一种分组，故事还一样吗？")
            repair_reasons.append("minor_missing_variant_question")

    if goal_type == "doudou_restate":
        if not any(token in final_reply for token in ["试着说", "说一遍", "原题", "这样说对吗"]):
            final_reply = _append_short_question(final_reply, "我试着说一遍，这样说对吗？")
            repair_reasons.append("minor_missing_restate_marker")

    if goal_type == "answer_explanation":
        if "学会" in final_reply:
            final_reply = _append_short_question("答案我听到啦，可是我还没学会方法。", "你能告诉我为什么吗？")
            repair_reasons.append("minor_premature_learned_answer_only")
        elif "为什么" not in final_reply and "方法" not in final_reply:
            final_reply = _append_short_question(final_reply, "你能告诉我为什么吗？")
            repair_reasons.append("minor_missing_answer_explanation")

    if goal_type == "repeated_addition_check":
        if not any(token in final_reply for token in ["相加", "几个", "重复加法"]):
            final_reply = _append_short_question(final_reply, "能说成几个相同的数相加吗？")
            repair_reasons.append("minor_missing_repeated_addition_question")

    if len(final_reply) > 120:
        return {
            "reply": draft,
            "final_reply_source": "rule_draft",
            "repair_applied": True,
            "repair_reason": "severe_too_long_after_light_repair",
        }

    if final_reply != reply and not repair_reasons:
        repair_reasons.append("minor_cleanup")

    if repair_reasons:
        return {
            "reply": final_reply,
            "final_reply_source": "llm_repaired",
            "repair_applied": True,
            "repair_reason": ";".join(repair_reasons),
        }

    return {
        "reply": reply,
        "final_reply_source": "llm_raw",
        "repair_applied": False,
        "repair_reason": None,
    }


def _light_clean_reply(reply):
    cleaned = " ".join(str(reply).strip().split())
    if cleaned and not cleaned.endswith(("。", "！", "？", ".", "!", "?")):
        cleaned = f"{cleaned}。"
    return cleaned


def _append_short_question(reply, question):
    if question in reply:
        return reply
    if len(reply) + len(question) > 120:
        return reply
    return f"{reply}{question}"


def _prepend_short_ack(reply, acknowledgement):
    if reply.startswith(acknowledgement):
        return reply
    if len(reply) + len(acknowledgement) > 120:
        return reply
    return f"{acknowledgement}{reply}"


def _severe_reply_issue(reply, task, classification, decision):
    normalized = _normalize(reply)
    if not reply:
        return "severe_empty_reply"
    if len(reply) > 120:
        return "severe_too_long"
    if _looks_english_or_garbled(reply):
        return "severe_english_or_garbled"
    adult_tone = ["as an ai", "作为ai", "我是ai", "根据题目", "标准答案", "正确答案", "解题步骤", "我们可以列式"]
    if any(token in normalized for token in adult_tone):
        return "severe_adult_teacher_tone"
    if _gives_complete_solution(reply, task):
        return "severe_complete_solution"

    forbidden = decision["goal"].get("avoid_asking", [])
    if any(phrase and phrase in reply for phrase in forbidden):
        return "severe_repeats_avoided_question"

    if classification["concept_state"].get("repeated_addition_given"):
        repeated_addition_questions = [
            "能写成重复加法吗",
            "写成重复加法吗",
            "几个相同的数相加吗",
        ]
        if any(phrase in reply for phrase in repeated_addition_questions):
            return "severe_reasks_repeated_addition"

    return None


def _looks_english_or_garbled(reply):
    if re.search(r"[A-Za-z]{12,}", reply):
        return True
    garbled_tokens = ["Ã", "Â", "å", "æ", "ç", "ð", "�"]
    return any(token in reply for token in garbled_tokens)


def _gives_complete_solution(reply, task):
    answer = str(task.get("answer", "")).strip()
    has_answer = bool(answer and answer in reply)
    teacher_markers = ["所以答案", "一共有", "列式", "等于", "算式"]
    return has_answer and sum(marker in reply for marker in teacher_markers) >= 2


def _next_concept_reply(concept_state):
    if not concept_state["groups_identified"]:
        return "我懂了一点点。题目里一共有几组或几盒呢？"
    if not concept_state["each_group_identified"]:
        return "我知道有几组了，那每组里面有几个呢？"
    if not concept_state["repeated_addition_given"]:
        return "我懂了一小步。那它能写成几个相同的数相加吗？"
    if not concept_state["multiplication_meaning_explained"]:
        return "我看懂4+4+4了！那为什么不能把3和4直接相加呢？"
    if not concept_state["variant_transfer_checked"]:
        return "我明白重复加法啦！那3个4和4个3在故事里是完全一样的吗？"
    return "我试着说一遍，你帮我看看有没有说对。"


def _build_debug(decision, classification, prompt_messages, reply, retry_used, raw_content_empty):
    goal = decision["goal"]
    return {
        "stage": decision["stage"],
        "next_stage": decision["next_stage"],
        "progress": decision["progress"],
        "action": decision["action"],
        "goal_type": goal["goal_type"],
        "goal_text": goal["goal_text"],
        "current_learning_goal": _learning_goal_label(goal),
        "expected_child_action": goal["expected_child_action"],
        "should_acknowledge": goal["should_acknowledge"],
        "avoid_asking": goal["avoid_asking"],
        "quality": classification["quality"],
        "quality_reason": classification["reason"],
        "signals": classification["signals"],
        "concept_state": classification["concept_state"],
        "reply_goal": decision["reply_goal"],
        "model_name": load_llm_config().model_name,
        "message_count": len(prompt_messages),
        "prompt_chars": sum(len(message.get("content", "")) for message in prompt_messages),
        "reply_chars": len(reply or ""),
        "retry_used": retry_used,
        "raw_content_empty": raw_content_empty,
    }


def _learning_goal_label(goal):
    labels = {
        "quantity_identification": "题目里有几组、每组有几个",
        "repeated_addition_check": "把数量说成几个相同的数相加",
        "misconception_check": "为什么不能直接把两个数相加",
        "variant_transfer": "换一种分组后故事是不是一样",
        "doudou_restate": "豆豆复述自己听懂的步骤",
        "gentle_restart": "先找回题目里的数量关系",
        "answer_explanation": "不只说答案，还要讲清方法",
    }
    return labels.get(goal.get("goal_type"), goal.get("goal_text", "继续把题讲清楚"))


def _is_empty_content_error(error):
    return "empty content" in str(error).lower()


def _clean_reply(reply):
    cleaned = " ".join(str(reply).strip().split())
    if not cleaned:
        raise ValueError("LLM returned empty reply after cleanup.")

    forbidden_prefixes = ("分析：", "Analysis:", "JSON", "标签：")
    for prefix in forbidden_prefixes:
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix):].strip()

    if len(cleaned) < 5:
        raise ValueError("LLM reply is too short after cleanup.")

    sentences = re.split(r"(?<=[。！？.!?])", cleaned)
    complete_sentences = [sentence.strip() for sentence in sentences if sentence.strip()]
    if len(complete_sentences) > 2:
        cleaned = "".join(complete_sentences[:2])

    sentence_endings = ("。", "！", "？", ".", "!", "?")
    if not cleaned.endswith(sentence_endings):
        return f"{cleaned}。"

    return cleaned
