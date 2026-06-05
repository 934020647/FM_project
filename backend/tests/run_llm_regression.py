import json
import sys
import urllib.error
import urllib.request
from pathlib import Path


BASE_URL = "http://localhost:8000"
CASES_PATH = Path(__file__).resolve().parent / "llm_cases.json"
SENTENCE_ENDINGS = ("。", "！", "？", ".", "!", "?", "~")
PROMPT_VARIANTS = ("plain", "doudou_simple", "doudou_structured")


def post_json(path, payload, timeout=220):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        f"{BASE_URL}{path}",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.status, json.loads(response.read().decode("utf-8"))


def load_cases():
    with CASES_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def check_case(case):
    payload = {
        "task_id": case["task_id"],
        "stage": case["stage"],
        "use_llm": True,
        "messages": case["messages"],
        "action": case.get("action", "send_message"),
    }
    expected = case.get("expected", {})
    result = {
        "id": case["id"],
        "stage": case["stage"],
        "status": "",
        "next_stage": "",
        "quality": "",
        "goal_type": "",
        "goal_text": "",
        "final_reply_source": "",
        "used_llm": False,
        "model_name": "",
        "prompt_variant": "",
        "used_history": False,
        "history_turns_used": 0,
        "history_chars": 0,
        "prompt_chars": 0,
        "similar_reply_retry_used": False,
        "repair_reason": "",
        "llm_raw_reply": "",
        "concept_state": {},
        "reply": "",
        "reply_chars": 0,
        "retry_used": False,
        "warnings": [],
        "failures": [],
        "fallback_reason": "",
        "error": "",
        "raw_content_empty": False,
    }

    try:
        http_status, data = post_json("/api/llm_chat", payload)
    except urllib.error.HTTPError as error:
        result["failures"].append(f"http_error={error.code}")
        return result
    except Exception as error:
        result["failures"].append(f"request_error={error}")
        return result

    if http_status != 200:
        result["failures"].append(f"http_status={http_status}")
        return result

    reply = str(data.get("reply", "")).strip()
    status = data.get("status", "")
    result["status"] = status
    result["next_stage"] = data.get("next_stage", "")
    result["quality"] = data.get("debug", {}).get("quality", "")
    result["goal_type"] = data.get("goal_type") or data.get("debug", {}).get("goal_type", "")
    result["goal_text"] = data.get("goal_text") or data.get("debug", {}).get("goal_text", "")
    llm_trace = data.get("llm_trace") or {}
    result["used_llm"] = bool(llm_trace.get("used_llm"))
    result["model_name"] = llm_trace.get("model_name") or data.get("debug", {}).get("model_name", "")
    result["prompt_variant"] = llm_trace.get("prompt_variant") or ""
    result["used_history"] = bool(llm_trace.get("used_history"))
    result["history_turns_used"] = int(llm_trace.get("history_turns_used") or 0)
    result["history_chars"] = int(llm_trace.get("history_chars") or 0)
    result["prompt_chars"] = int(llm_trace.get("prompt_chars") or 0)
    result["similar_reply_retry_used"] = bool(llm_trace.get("similar_reply_retry_used"))
    result["final_reply_source"] = llm_trace.get("final_reply_source", "")
    result["repair_reason"] = llm_trace.get("repair_reason") or ""
    result["llm_raw_reply"] = llm_trace.get("llm_raw_reply") or ""
    result["concept_state"] = data.get("concept_state") or data.get("debug", {}).get("concept_state", {})
    result["reply"] = reply
    result["reply_chars"] = len(reply)
    result["retry_used"] = bool(data.get("retry_used") or data.get("debug", {}).get("retry_used"))
    result["fallback_reason"] = data.get("fallback_reason", "")
    result["error"] = data.get("error", "")
    result["raw_content_empty"] = bool(data.get("debug", {}).get("raw_content_empty"))

    if status not in {"llm", "mock_fallback", "rule"}:
        result["failures"].append(f"unexpected_status={status}")
    if result["next_stage"] in expected.get("must_not_next_stages", []):
        result["failures"].append(f"forbidden_next_stage={result['next_stage']}")

    allowed_next_stages = expected.get("allow_next_stages", [])
    if allowed_next_stages and result["next_stage"] not in allowed_next_stages:
        result["failures"].append(
            f"unexpected_next_stage={result['next_stage']} allowed={','.join(allowed_next_stages)}"
        )

    expected_quality = expected.get("quality")
    if expected_quality and result["quality"] != expected_quality:
        result["failures"].append(
            f"unexpected_quality={result['quality']} expected={expected_quality}"
        )

    expected_goal_type = expected.get("goal_type")
    if expected_goal_type and result["goal_type"] != expected_goal_type:
        result["failures"].append(
            f"unexpected_goal_type={result['goal_type']} expected={expected_goal_type}"
        )

    allowed_goal_types = expected.get("allow_goal_types", [])
    if allowed_goal_types and result["goal_type"] not in allowed_goal_types:
        result["failures"].append(
            f"unexpected_goal_type={result['goal_type']} allowed={','.join(allowed_goal_types)}"
        )

    if "used_llm" in expected and result["used_llm"] != expected["used_llm"]:
        result["failures"].append(
            f"unexpected_used_llm={result['used_llm']} expected={expected['used_llm']}"
        )

    allowed_sources = expected.get("allowed_final_reply_sources", [])
    if allowed_sources and result["final_reply_source"] not in allowed_sources:
        result["failures"].append(
            f"unexpected_final_reply_source={result['final_reply_source']} allowed={','.join(allowed_sources)}"
        )

    expected_prompt_variant = expected.get("prompt_variant")
    if expected_prompt_variant and result["prompt_variant"] != expected_prompt_variant:
        result["failures"].append(
            f"unexpected_prompt_variant={result['prompt_variant']} expected={expected_prompt_variant}"
        )

    if "used_history" in expected and result["used_history"] != expected["used_history"]:
        result["failures"].append(
            f"unexpected_used_history={result['used_history']} expected={expected['used_history']}"
        )

    min_history_turns = expected.get("min_history_turns")
    if min_history_turns is not None and result["history_turns_used"] < min_history_turns:
        result["failures"].append(
            f"history_turns_too_low={result['history_turns_used']} expected>={min_history_turns}"
        )

    forbidden_prompt_variants = expected.get("forbidden_prompt_variants", [])
    if result["prompt_variant"] in forbidden_prompt_variants:
        result["failures"].append(f"forbidden_prompt_variant={result['prompt_variant']}")

    if expected.get("llm_raw_reply_required") and not result["llm_raw_reply"]:
        result["failures"].append("missing_llm_raw_reply")

    for key, expected_value in expected.get("concept_state", {}).items():
        actual_value = result["concept_state"].get(key)
        if actual_value != expected_value:
            result["failures"].append(
                f"unexpected_concept_state.{key}={actual_value} expected={expected_value}"
            )

    if not reply:
        result["failures"].append("empty_reply")
    if reply and not reply.endswith(SENTENCE_ENDINGS):
        result["failures"].append("incomplete_sentence")

    min_chars = expected.get("min_reply_chars", 1)
    max_chars = expected.get("max_reply_chars", 200)
    if reply and len(reply) < min_chars:
        result["failures"].append(f"reply_too_short={len(reply)}")
    if len(reply) > max_chars:
        result["warnings"].append(f"reply_too_long={len(reply)}")

    for phrase in expected.get("must_not_contain", []):
        if phrase and phrase in reply:
            result["warnings"].append(f"contains suspicious phrase: {phrase}")

    for phrase in expected.get("forbidden_reply_contains", []):
        if phrase and phrase in reply:
            result["failures"].append(f"contains forbidden phrase: {phrase}")

    required_any = expected.get("reply_must_contain_any", [])
    if required_any and not any(phrase in reply for phrase in required_any):
        result["failures"].append(
            f"reply_missing_any={','.join(required_any)}"
        )

    if status == "mock_fallback":
        result["warnings"].append(f"fallback: {result['fallback_reason'] or data.get('error', '')}")

    return result


def check_probe():
    payload = {
        "message": "不是3+4，因为有3盒，每盒4支，是4+4+4。"
    }
    result = {
        "id": "probe_chat_probe",
        "status": "",
        "variant": "chat_probe",
        "reply": "",
        "reply_chars": 0,
        "content_length": 0,
        "finish_reason": "",
        "failures": [],
        "warnings": [],
    }
    try:
        http_status, data = post_json("/api/llm/chat_probe", payload)
    except Exception as error:
        result["warnings"].append(f"request_error={error}")
        return result

    if http_status != 200:
        result["warnings"].append(f"http_status={http_status}")
        return result

    debug = data.get("debug", {})
    reply = str(data.get("reply", "")).strip()
    result["status"] = data.get("status", "")
    result["reply"] = reply
    result["reply_chars"] = len(reply)
    result["content_length"] = debug.get("content_length", 0)
    result["finish_reason"] = debug.get("finish_reason") or ""

    if result["status"] != "llm":
        result["warnings"].append(f"probe_status={result['status']} error={debug.get('error', '')}")
    if not reply:
        result["warnings"].append("empty_probe_reply")
    return result


def check_prompt_variant(variant):
    payload = {
        "message": "应该是4+4+4",
        "variant": variant,
    }
    result = {
        "id": f"prompt_variant_{variant}",
        "status": "",
        "variant": variant,
        "reply": "",
        "reply_chars": 0,
        "content_length": 0,
        "finish_reason": "",
        "failures": [],
        "warnings": [],
    }
    try:
        http_status, data = post_json("/api/llm/chat_prompt_test", payload)
    except Exception as error:
        result["failures"].append(f"request_error={error}")
        return result

    if http_status != 200:
        result["failures"].append(f"http_status={http_status}")
        return result

    debug = data.get("debug", {})
    reply = str(data.get("reply", "")).strip()
    result["status"] = data.get("status", "")
    result["reply"] = reply
    result["reply_chars"] = len(reply)
    result["content_length"] = debug.get("content_length", 0)
    result["finish_reason"] = debug.get("finish_reason") or ""

    if result["status"] != "llm":
        result["warnings"].append(f"variant_status={result['status']} error={debug.get('error', '')}")
    if not reply:
        result["warnings"].append("empty_variant_reply")
    return result


def print_probe_result(result):
    label = "PASS"
    if result["failures"]:
        label = "FAIL"
    elif result["warnings"]:
        label = "WARN"
    print(
        f"[{label}] {result['id']} variant={result['variant']} "
        f"status={result['status'] or '-'} content_length={result['content_length']} "
        f"finish_reason={result['finish_reason'] or '-'}"
    )
    for failure in result["failures"]:
        print(f"  fail: {failure}")
    for warning in result["warnings"]:
        print(f"  warn: {warning}")
    if result["reply"]:
        print(f"  reply: {result['reply']}")


def print_result(result):
    label = "PASS"
    if result["failures"]:
        label = "FAIL"
    elif result["warnings"]:
        label = "WARN"

    retry_text = str(result["retry_used"]).lower()
    print(
        f"[{label}] {result['id']} stage={result['stage']} "
        f"status={result['status'] or '-'} next={result['next_stage'] or '-'} "
        f"quality={result['quality'] or '-'} goal={result['goal_type'] or '-'} "
        f"source={result['final_reply_source'] or '-'} "
        f"used_llm={str(result['used_llm']).lower()} "
        f"history={str(result['used_history']).lower()}:{result['history_turns_used']} "
        f"prompt={result['prompt_variant'] or '-'} "
        f"model={result['model_name'] or '-'} "
        f"reply_chars={result['reply_chars']} "
        f"retry={retry_text}"
    )
    for failure in result["failures"]:
        print(f"  fail: {failure}")
    for warning in result["warnings"]:
        print(f"  warn: {warning}")
    if result["reply"]:
        print(f"  reply: {result['reply']}")
    if result["llm_raw_reply"]:
        print(f"  llm_raw_reply: {result['llm_raw_reply']}")
    if result["repair_reason"]:
        print(f"  repair_reason: {result['repair_reason']}")


def main():
    cases = load_cases()

    print("Prompt probes:", flush=True)
    probe_results = []
    probe_result = check_probe()
    probe_results.append(probe_result)
    print_probe_result(probe_result)
    for variant in PROMPT_VARIANTS:
        result = check_prompt_variant(variant)
        probe_results.append(result)
        print_probe_result(result)

    print("\nChat regression:", flush=True)
    results = []
    for case in cases:
        result = check_case(case)
        results.append(result)
        print_result(result)

    total = len(results)
    llm_success = sum(1 for item in results if item["status"] == "llm")
    fallback = sum(1 for item in results if item["status"] == "mock_fallback")
    used_llm_count = sum(1 for item in results if item["used_llm"])
    not_used_llm_count = sum(1 for item in results if not item["used_llm"])
    used_history_count = sum(1 for item in results if item["used_history"])
    not_used_history_count = sum(1 for item in results if not item["used_history"])
    history_turns_used = [item["history_turns_used"] for item in results]
    similar_reply_retry_count = sum(1 for item in results if item["similar_reply_retry_used"])
    empty_reply = sum(1 for item in results if "empty_reply" in item["failures"])
    incomplete_sentence = sum(
        1 for item in results if "incomplete_sentence" in item["failures"]
    )
    raw_empty = sum(1 for item in results if item["raw_content_empty"])
    warnings = sum(len(item["warnings"]) for item in results)
    failed_cases = [item["id"] for item in results if item["failures"]]
    failed_probes = [item["id"] for item in probe_results if item["failures"]]
    covered_stages = sorted({item["stage"] for item in results})
    llm_stages = sorted({item["stage"] for item in results if item["status"] == "llm"})
    qualities = sorted({item["quality"] for item in results if item["quality"]})
    goal_types = sorted({item["goal_type"] for item in results if item["goal_type"]})
    source_counts = {
        "llm_raw": sum(1 for item in results if item["final_reply_source"] == "llm_raw"),
        "llm_repaired": sum(1 for item in results if item["final_reply_source"] == "llm_repaired"),
        "rule_draft": sum(1 for item in results if item["final_reply_source"] == "rule_draft"),
        "mock_fallback": sum(1 for item in results if item["final_reply_source"] == "mock_fallback"),
    }
    prompt_variant_counts = {}
    for item in results:
        variant = item["prompt_variant"] or "-"
        prompt_variant_counts[variant] = prompt_variant_counts.get(variant, 0) + 1
    low_quality_llm_success_count = sum(
        1
        for item in results
        if item["quality"] in {"off_topic", "too_short", "answer_only", "confused"}
        and item["used_llm"]
        and item["final_reply_source"] in {"llm_raw", "llm_repaired"}
    )
    main_llm_chat_status = next(
        (item["status"] for item in results if item["id"] == "case_repeated_addition_001"),
        "",
    )

    print("\nSummary:")
    print(f"total={total}")
    print(f"llm_success={llm_success}")
    print(f"fallback={fallback}")
    print(f"used_llm_count={used_llm_count}")
    print(f"not_used_llm_count={not_used_llm_count}")
    print(f"used_history_count={used_history_count}")
    print(f"not_used_history_count={not_used_history_count}")
    print(f"history_turns_used={','.join(str(value) for value in history_turns_used)}")
    print(f"similar_reply_retry_count={similar_reply_retry_count}")
    print(f"empty_reply={empty_reply}")
    print(f"incomplete_sentence={incomplete_sentence}")
    print(f"raw_empty={raw_empty}")
    print(f"probe_status={probe_results[0]['status']}")
    for item in probe_results[1:]:
        print(f"{item['variant']}_variant_status={item['status']}")
    print(f"main_llm_chat_status={main_llm_chat_status or '-'}")
    print(f"warnings={warnings}")
    print(f"covered_stages={','.join(covered_stages)}")
    print(f"llm_stages={','.join(llm_stages)}")
    print(f"qualities={','.join(qualities)}")
    print(f"goal_types={','.join(goal_types)}")
    print("final_reply_source_counts:")
    for source, count in source_counts.items():
        print(f"  {source}: {count}")
    print("prompt_variant_counts:")
    for variant, count in sorted(prompt_variant_counts.items()):
        print(f"  {variant}: {count}")
    print(f"low_quality_llm_success_count={low_quality_llm_success_count}")
    print(f"failed_probes={','.join(failed_probes) if failed_probes else 'none'}")
    print(f"failed_cases={','.join(failed_cases) if failed_cases else 'none'}")

    acceptance_failures = []
    if fallback:
        acceptance_failures.append("mock_fallback_not_zero")
    if empty_reply:
        acceptance_failures.append("empty_reply_not_zero")
    if "history_aware_doudou_v1" not in prompt_variant_counts:
        acceptance_failures.append("missing_history_aware_prompt_variant")
    if not used_history_count:
        acceptance_failures.append("used_history_count_zero")

    print(f"acceptance_failures={','.join(acceptance_failures) if acceptance_failures else 'none'}")

    if failed_cases or acceptance_failures:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
