from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from llm_client import call_llm_debug, get_llm_config_status, load_llm_config
from services.evaluation_service import build_mock_evaluation_report
from services.llm_chat_service import (
    build_chat_probe_reply,
    build_chat_prompt_test_reply,
    build_llm_chat_debug_reply,
    build_llm_chat_reply,
)
from services.llm_evaluation_service import build_llm_evaluation_report
from services.mock_chat_service import build_mock_chat_reply
from services.recommendation_service import build_next_task_recommendation
from services.task_service import build_started_task, find_task, get_modes, get_task_list
from services.unclear_book_service import (
    add_records_from_report,
    clear_unclear_book,
    get_unclear_book,
)


app = FastAPI(title="Feynman AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class StartTaskRequest(BaseModel):
    task_id: str


class ChatMessage(BaseModel):
    role: str
    content: str


class MockChatRequest(BaseModel):
    task_id: str
    messages: list[ChatMessage] = Field(default_factory=list)
    stage: str
    use_llm: bool = False
    action: str = "send_message"
    model_preference: str | None = None


class MockEvaluateRequest(BaseModel):
    task_id: str
    messages: list[ChatMessage] = Field(default_factory=list)
    completed: bool = False
    use_llm: bool = False
    model_preference: str | None = None


class NextTaskRequest(BaseModel):
    current_task_id: str
    report: dict = Field(default_factory=dict)


class LlmPingRequest(BaseModel):
    model_preference: str | None = None
    message: str = "请用一句话回复：DeepSeek连接正常。"


class LlmChatDebugRequest(BaseModel):
    message: str


class LlmChatProbeRequest(BaseModel):
    message: str = "I think it's not 3+4, it's 4+4+4."


class LlmChatPromptTestRequest(BaseModel):
    message: str = "应该是4+4+4"
    variant: str = "plain"


@app.get("/")
def read_root():
    return {
        "service": "feynman-ai-backend",
        "message": "Backend is running. Visit /api/health for health check.",
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "feynman-ai-backend",
        "message": "Backend is running.",
    }


@app.get("/api/llm/status")
def llm_status():
    config = get_llm_config_status()
    has_valid_config = (
        config["env_exists"]
        and config["has_api_key"]
        and bool(config["base_url"])
        and bool(config["model_name"])
    )

    return {
        "status": "ok" if has_valid_config else "config_error",
        "provider": "deepseek",
        "config": config,
    }


@app.post("/api/llm/ping")
def llm_ping(payload: LlmPingRequest | None = None):
    ping_message = payload.message if payload else "请用一句话回复：DeepSeek连接正常。"
    config = load_llm_config()
    prompt_messages = [
        {
            "role": "system",
            "content": "你是一个用于本地调试的连接检查助手。请只用一句简短中文回复。",
        },
        {
            "role": "user",
            "content": ping_message,
        },
    ]

    result = call_llm_debug(
        prompt_messages,
        temperature=1.0,
        model_preference=payload.model_preference if payload else None,
    )
    if not result.get("ok"):
        return {
            "status": "error",
            "provider": "deepseek",
            "model_name": result.get("model") or config.model_name,
            "message": "LLM API ping failed.",
            "error": result.get("error") or "LLM API ping failed.",
        }

    usage = result.get("usage") or {}
    return {
        "status": "llm",
        "provider": "deepseek",
        "model_name": result.get("model") or config.model_name,
        "message": "LLM API is reachable.",
        "reply": result.get("content", ""),
        "debug": {
            "finish_reason": result.get("finish_reason"),
            "content_length": result.get("content_length", 0),
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "total_tokens": usage.get("total_tokens"),
        },
    }


@app.get("/api/modes")
def read_modes():
    return {"modes": get_modes()}


@app.get("/api/tasks")
def read_tasks(mode: str | None = None):
    return {"tasks": get_task_list(mode)}


@app.post("/api/start_task")
def start_task(payload: StartTaskRequest):
    task = find_task(payload.task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task '{payload.task_id}' was not found.",
        )

    return {"task": build_started_task(task)}


@app.post("/api/mock_chat")
def mock_chat(payload: MockChatRequest):
    try:
        response = build_mock_chat_reply(
            task_id=payload.task_id,
            messages=[message.model_dump() for message in payload.messages],
            stage=payload.stage,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if response is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task '{payload.task_id}' was not found.",
        )

    return response


@app.post("/api/mock_evaluate")
def mock_evaluate(payload: MockEvaluateRequest):
    report = build_mock_evaluation_report(
        task_id=payload.task_id,
        messages=[message.model_dump() for message in payload.messages],
        completed=payload.completed,
    )

    if report is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task '{payload.task_id}' was not found.",
        )

    add_records_from_report(report)
    return {"report": report, "status": "mock"}


@app.get("/api/unclear_book")
def read_unclear_book():
    return {"items": get_unclear_book()}


@app.post("/api/clear_unclear_book")
def clear_mock_unclear_book():
    clear_unclear_book()
    return {
        "message": "Mock unclear book cleared.",
        "status": "ok",
    }


@app.post("/api/next_task")
def next_task(payload: NextTaskRequest):
    recommendation = build_next_task_recommendation(
        current_task_id=payload.current_task_id,
        report=payload.report,
    )

    if recommendation is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task '{payload.current_task_id}' was not found.",
        )

    return {"recommendation": recommendation}


@app.post("/api/llm_chat")
def llm_chat(payload: MockChatRequest):
    try:
        response = build_llm_chat_reply(
            task_id=payload.task_id,
            messages=[message.model_dump() for message in payload.messages],
            stage=payload.stage,
            action=payload.action,
            model_preference=payload.model_preference,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if response is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task '{payload.task_id}' was not found.",
        )

    return response


@app.post("/api/llm/chat_debug")
def llm_chat_debug(payload: LlmChatDebugRequest):
    return build_llm_chat_debug_reply(payload.message)


@app.post("/api/llm/chat_probe")
def llm_chat_probe(payload: LlmChatProbeRequest | None = None):
    probe_message = payload.message if payload else "I think it's not 3+4, it's 4+4+4."
    return build_chat_probe_reply(probe_message)


@app.post("/api/llm/chat_prompt_test")
def llm_chat_prompt_test(payload: LlmChatPromptTestRequest):
    try:
        return build_chat_prompt_test_reply(payload.message, payload.variant)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/api/llm_evaluate")
def llm_evaluate(payload: MockEvaluateRequest):
    response = build_llm_evaluation_report(
        task_id=payload.task_id,
        messages=[message.model_dump() for message in payload.messages],
        completed=payload.completed,
        model_preference=payload.model_preference,
    )

    if response is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task '{payload.task_id}' was not found.",
        )

    add_records_from_report(response["report"])
    return response
