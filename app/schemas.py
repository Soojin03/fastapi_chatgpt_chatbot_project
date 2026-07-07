# app/schemas.py
# ------------------------------------------------------------
# 이 파일은 FastAPI 요청(Request)과 응답(Response)의 데이터 형식을 정의합니다.
# Pydantic 모델을 사용하면 잘못된 데이터가 들어왔을 때 FastAPI가 자동으로 검증합니다.
# ------------------------------------------------------------

from typing import List, Optional
from pydantic import BaseModel, Field


# 채팅 메시지 1개의 구조를 정의하는 클래스입니다.
class ChatMessage(BaseModel):
    role: str = Field(
        ...,
        description="메시지 역할: system, user, assistant 중 하나",
        examples=["user"],
    )
    content: str = Field(
        ...,
        min_length=1,
        description="메시지 본문",
        examples=["FastAPI가 무엇인가요?"],
    )


# ============================================================
# [추가] 모델 파라미터 설정을 위한 스키마
# 프론트엔드 설정 패널에서 전달하는 값들을 검증합니다.
# ============================================================
class ModelSettings(BaseModel):
    # 사용할 OpenAI 모델명입니다. 기본값은 서버 환경 변수에서 결정됩니다.
    model: Optional[str] = Field(
        default=None,
        description="사용할 OpenAI 모델명 (예: gpt-4o-mini, gpt-4o, gpt-4.1-mini 등)",
        examples=["gpt-4o-mini"],
    )

    # temperature는 답변의 창의성 정도를 조절합니다. (0.0 ~ 2.0)
    temperature: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="답변의 창의성 (0.0=일관적, 2.0=매우 다양)",
        examples=[0.7],
    )

    # top_p는 핵 샘플링(nucleus sampling) 파라미터입니다. (0.0 ~ 1.0)
    top_p: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="핵 샘플링 확률 (0.0 ~ 1.0)",
        examples=[1.0],
    )

    # max_output_tokens는 응답의 최대 토큰 수입니다.
    max_output_tokens: Optional[int] = Field(
        default=None,
        ge=1,
        le=16384,
        description="응답 최대 토큰 수 (1 ~ 16384)",
        examples=[2048],
    )


# 클라이언트가 /api/chat 엔드포인트로 보낼 요청 데이터 구조입니다.
class ChatRequest(BaseModel):
    # message는 사용자가 새로 입력한 질문입니다.
    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="사용자가 입력한 새 질문",
        examples=["파이썬 FastAPI의 장점을 알려줘"],
    )

    # history는 이전 대화 내역입니다.
    history: List[ChatMessage] = Field(
        default_factory=list,
        description="이전 대화 내역 (문맥 유지를 위해 사용)",
    )

    # [추가] system_instruction은 챗봇의 역할/성격을 지정하는 시스템 프롬프트입니다.
    system_instruction: Optional[str] = Field(
        default=None,
        max_length=4000,
        description="시스템 인스트럭션 (챗봇 역할 및 답변 스타일 지정)",
        examples=["너는 한국어로 친절하게 답변하는 AI 어시스턴트이다."],
    )

    # [추가] 모델 설정 파라미터입니다.
    settings: Optional[ModelSettings] = Field(
        default=None,
        description="모델 파라미터 설정 (model, temperature, top_p, max_output_tokens)",
    )


# 서버가 클라이언트에게 돌려줄 응답 데이터 구조입니다.
class ChatResponse(BaseModel):
    reply: str = Field(
        ...,
        description="챗봇 답변",
        examples=["FastAPI는 파이썬 기반의 빠른 웹 API 프레임워크입니다."],
    )
    used_demo_mode: bool = Field(
        default=False,
        description="OPENAI_API_KEY가 없어서 데모 응답을 사용했는지 여부",
    )
    # [추가] 실제 사용된 모델명을 응답에 포함합니다.
    model_used: Optional[str] = Field(
        default=None,
        description="실제 사용된 모델명",
    )