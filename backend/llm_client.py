import os
import re
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


ENV_PATH = Path(__file__).resolve().parent / ".env"
DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL_NAME = "deepseek-v4-flash"
SUPPORTED_MODELS = {
    "pro": "deepseek-v4-pro",
    "flash": "deepseek-v4-flash",
}
DEFAULT_TEMPERATURE = 1.0
DEFAULT_TIMEOUT_SECONDS = 90.0
DEFAULT_GUARD_TIMEOUT_SECONDS = 105.0
DEFAULT_MAX_TOKENS = 800
DEFAULT_REASONING_EFFORT = "high"
DEFAULT_EXTRA_BODY = {"thinking": {"type": "enabled"}}

load_dotenv(ENV_PATH, override=True)


@dataclass(frozen=True)
class LLMConfig:
    api_key: str
    base_url: str
    model_name: str


class LLMCallError(RuntimeError):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def load_llm_config() -> LLMConfig:
    load_dotenv(ENV_PATH, override=True)
    return LLMConfig(
        api_key=os.getenv("DEEPSEEK_API_KEY", ""),
        base_url=os.getenv("DEEPSEEK_BASE_URL", DEFAULT_BASE_URL),
        model_name=os.getenv("MODEL_NAME") or os.getenv("DEEPSEEK_MODEL_NAME", DEFAULT_MODEL_NAME),
    )


def is_llm_configured() -> bool:
    return bool(load_llm_config().api_key)


def resolve_model_name(model_preference: str | None = None) -> str:
    preference = (model_preference or "").strip().lower()
    if preference in SUPPORTED_MODELS:
        return SUPPORTED_MODELS[preference]
    return load_llm_config().model_name


def get_llm_config_status() -> dict:
    config = load_llm_config()
    return {
        "env_path": str(ENV_PATH),
        "env_exists": ENV_PATH.exists(),
        "has_api_key": bool(config.api_key),
        "api_key_preview": _preview_api_key(config.api_key),
        "base_url": config.base_url if config.base_url else None,
        "model_name": config.model_name if config.model_name else None,
        "default_model_name": config.model_name if config.model_name else None,
        "supported_models": [
            {"id": "pro", "name": SUPPORTED_MODELS["pro"], "label": "高质量 Pro"},
            {"id": "flash", "name": SUPPORTED_MODELS["flash"], "label": "快速 Flash"},
        ],
        "temperature": DEFAULT_TEMPERATURE,
        "timeout_seconds": DEFAULT_TIMEOUT_SECONDS,
        "reasoning_effort": DEFAULT_REASONING_EFFORT,
        "thinking": DEFAULT_EXTRA_BODY["thinking"]["type"],
    }


def call_llm(
    messages: list[dict],
    temperature: float = 1.0,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    response_format: dict | None = None,
    model_preference: str | None = None,
) -> str:
    executor = ThreadPoolExecutor(max_workers=1)
    future = executor.submit(
        _call_llm_once,
        messages,
        temperature,
        max_tokens,
        response_format,
        model_preference,
    )

    try:
        return future.result(timeout=DEFAULT_GUARD_TIMEOUT_SECONDS)
    except FutureTimeout as error:
        future.cancel()
        raise LLMCallError(
            f"LLM call timed out after {DEFAULT_GUARD_TIMEOUT_SECONDS} seconds.",
        ) from error
    finally:
        executor.shutdown(wait=False, cancel_futures=True)


def call_llm_debug(
    messages: list[dict],
    temperature: float = 1.0,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    response_format: dict | None = None,
    model_preference: str | None = None,
) -> dict:
    executor = ThreadPoolExecutor(max_workers=1)
    future = executor.submit(
        _call_llm_debug_once,
        messages,
        temperature,
        max_tokens,
        response_format,
        model_preference,
    )

    try:
        return future.result(timeout=DEFAULT_GUARD_TIMEOUT_SECONDS)
    except FutureTimeout:
        future.cancel()
        return {
            "ok": False,
            "content": "",
            "content_length": 0,
            "error": f"LLM call timed out after {DEFAULT_GUARD_TIMEOUT_SECONDS} seconds.",
            "finish_reason": None,
            "model": resolve_model_name(model_preference),
            "usage": {},
            "raw_has_choices": False,
            "raw_choice_count": 0,
        }
    finally:
        executor.shutdown(wait=False, cancel_futures=True)


def _call_llm_once(
    messages: list[dict],
    temperature: float,
    max_tokens: int,
    response_format: dict | None,
    model_preference: str | None,
) -> str:
    config = load_llm_config()
    model_name = resolve_model_name(model_preference)

    if not config.api_key:
        raise LLMCallError(
            f"DEEPSEEK_API_KEY is not configured. env_path={ENV_PATH}, env_exists={ENV_PATH.exists()}",
        )

    try:
        client = OpenAI(
            api_key=config.api_key,
            base_url=config.base_url,
            timeout=DEFAULT_TIMEOUT_SECONDS,
        )
        request_kwargs = {
            "model": model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "reasoning_effort": DEFAULT_REASONING_EFFORT,
            "extra_body": DEFAULT_EXTRA_BODY,
        }
        if response_format is not None:
            request_kwargs["response_format"] = response_format

        response = client.chat.completions.create(**request_kwargs)
        content = response.choices[0].message.content
    except Exception as error:
        raise LLMCallError(
            _sanitize_error_message(error, config.api_key),
            status_code=getattr(error, "status_code", None),
        ) from error

    if not content:
        raise LLMCallError("LLM call returned empty content.")

    return content.strip()


def _call_llm_debug_once(
    messages: list[dict],
    temperature: float,
    max_tokens: int,
    response_format: dict | None,
    model_preference: str | None,
) -> dict:
    config = load_llm_config()
    model_name = resolve_model_name(model_preference)

    if not config.api_key:
        return {
            "ok": False,
            "content": "",
            "content_length": 0,
            "error": f"DEEPSEEK_API_KEY is not configured. env_path={ENV_PATH}, env_exists={ENV_PATH.exists()}",
            "finish_reason": None,
            "model": model_name,
            "usage": {},
            "raw_has_choices": False,
            "raw_choice_count": 0,
        }

    try:
        client = OpenAI(
            api_key=config.api_key,
            base_url=config.base_url,
            timeout=DEFAULT_TIMEOUT_SECONDS,
        )
        request_kwargs = {
            "model": model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "reasoning_effort": DEFAULT_REASONING_EFFORT,
            "extra_body": DEFAULT_EXTRA_BODY,
        }
        if response_format is not None:
            request_kwargs["response_format"] = response_format

        response = client.chat.completions.create(**request_kwargs)
    except Exception as error:
        return {
            "ok": False,
            "content": "",
            "content_length": 0,
            "error": _sanitize_error_message(error, config.api_key),
            "finish_reason": None,
            "model": model_name,
            "usage": {},
            "raw_has_choices": False,
            "raw_choice_count": 0,
        }

    choices = getattr(response, "choices", []) or []
    first_choice = choices[0] if choices else None
    message = getattr(first_choice, "message", None) if first_choice else None
    raw_content = getattr(message, "content", None) if message else None
    content = raw_content.strip() if isinstance(raw_content, str) else ""
    usage = getattr(response, "usage", None)
    usage_data = {}
    if usage:
        usage_data = {
            "prompt_tokens": getattr(usage, "prompt_tokens", None),
            "completion_tokens": getattr(usage, "completion_tokens", None),
            "total_tokens": getattr(usage, "total_tokens", None),
        }

    return {
        "ok": bool(content),
        "content": content,
        "content_length": len(content),
        "error": None if content else "LLM returned empty content.",
        "finish_reason": getattr(first_choice, "finish_reason", None) if first_choice else None,
        "model": getattr(response, "model", None) or model_name,
        "usage": usage_data,
        "raw_has_choices": bool(choices),
        "raw_choice_count": len(choices),
    }


def _preview_api_key(api_key: str) -> str | None:
    if not api_key:
        return None
    if len(api_key) <= 8:
        return f"{api_key[:2]}****"
    return f"{api_key[:3]}****{api_key[-4:]}"


def _sanitize_error_message(error: Exception, api_key: str) -> str:
    status_code = getattr(error, "status_code", None)
    error_type = error.__class__.__name__
    message = str(error)

    if api_key:
        message = message.replace(api_key, _preview_api_key(api_key) or "[redacted]")

    message = re.sub(r"sk-[A-Za-z0-9_\-]+", "sk-****", message)
    prefix = f"{error_type}"
    if status_code:
        prefix = f"{prefix} status_code={status_code}"

    return f"{prefix}: {message}"
