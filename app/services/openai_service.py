# app/services/openai_service.py
# ------------------------------------------------------------
# 이 파일은 OpenAI API 호출 로직을 담당합니다.
# [수정] system_instruction과 모델 파라미터 설정 기능이 추가되었습니다.
# ------------------------------------------------------------

import os
from typing import List, Optional
from dotenv import load_dotenv
from openai import OpenAI
from app.schemas import ChatMessage, ModelSettings

load_dotenv()

# 기본 모델명과 API 키를 환경 변수에서 읽습니다.
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

# 기본 시스템 인스트럭션입니다.
# 프론트엔드에서 별도로 지정하지 않으면 이 값을 사용합니다.
DEFAULT_SYSTEM_INSTRUCTION = "너는 한국어로 친절하고 정확하게 답변하는 FastAPI 기반 ChatGPT 챗봇이다."


def generate_chat_reply(
    message: str,
    history: List[ChatMessage],
    system_instruction: Optional[str] = None,
    settings: Optional[ModelSettings] = None,
) -> tuple[str, bool, str]:
    """
    사용자 질문과 이전 대화 내역을 받아 챗봇 답변을 생성합니다.

    Args:
        message: 사용자가 새로 입력한 질문
        history: 이전 대화 내역 (문맥 유지)
        system_instruction: 시스템 인스트럭션 (None이면 기본값 사용)
        settings: 모델 파라미터 설정 (None이면 기본값 사용)

    Returns:
        (답변 텍스트, 데모 모드 여부, 사용된 모델명)
    """

    # ── 실제 사용할 파라미터 결정 ──
    # settings가 None이거나 개별 필드가 None이면 기본값을 사용합니다.
    use_model = (settings.model if settings and settings.model else OPENAI_MODEL)
    use_temperature = (settings.temperature if settings and settings.temperature is not None else 0.7)
    use_top_p = (settings.top_p if settings and settings.top_p is not None else 1.0)
    use_max_tokens = (settings.max_output_tokens if settings and settings.max_output_tokens else None)

    # 시스템 인스트럭션이 지정되지 않았으면 기본값을 사용합니다.
    use_system = system_instruction if system_instruction else DEFAULT_SYSTEM_INSTRUCTION

    # ── API 키가 없으면 데모 모드 ──
    if client is None:
        demo_reply = (
            "현재 OPENAI_API_KEY가 설정되어 있지 않아 데모 모드로 응답합니다. "
            "실제 ChatGPT 답변을 받으려면 프로젝트 루트의 .env 파일에 "
            "OPENAI_API_KEY 값을 설정하세요.\n\n"
            f"[설정 정보]\n"
            f"- 모델: {use_model}\n"
            f"- Temperature: {use_temperature}\n"
            f"- Top P: {use_top_p}\n"
            f"- Max Tokens: {use_max_tokens or '제한 없음'}\n"
            f"- System Instruction: {use_system}\n\n"
            f"입력한 질문: {message}"
        )
        return demo_reply, True, use_model

    # ── OpenAI API 메시지 구성 ──
    # 시스템 인스트럭션을 첫 번째 메시지로 추가합니다.
    messages = [{"role": "system", "content": use_system}]

    # 이전 대화 내역을 추가하여 문맥을 유지합니다.
    for item in history:
        if item.role in {"user", "assistant", "system"}:
            messages.append({"role": item.role, "content": item.content})

    # 현재 사용자 질문을 마지막에 추가합니다.
    messages.append({"role": "user", "content": message})

    # ── API 호출 파라미터 구성 ──
    api_kwargs = {
        "model": use_model,
        "messages": messages,
        "temperature": use_temperature,
        "top_p": use_top_p,
    }

    # max_tokens는 값이 있을 때만 전달합니다. (None이면 API 기본값 사용)
    if use_max_tokens is not None:
        api_kwargs["max_tokens"] = use_max_tokens

    # OpenAI Chat Completions API를 호출합니다.
    completion = client.chat.completions.create(**api_kwargs)

    reply = completion.choices[0].message.content or "응답 내용이 비어 있습니다."

    # 실제 사용된 모델명을 응답에서 가져옵니다.
    actual_model = completion.model or use_model

    return reply, False, actual_model