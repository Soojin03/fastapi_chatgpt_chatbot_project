# app/main.py
# ------------------------------------------------------------
# FastAPI 애플리케이션의 시작 파일입니다.
# [수정] system_instruction과 모델 설정 파라미터를 서비스 함수에 전달합니다.
# ------------------------------------------------------------

from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import ChatRequest, ChatResponse
from app.services.openai_service import generate_chat_reply

app = FastAPI(
    title="FastAPI ChatGPT ChatBot",
    description="문맥 유지, System Instruction, 모델 파라미터 설정 기능이 포함된 ChatGPT 챗봇 앱입니다.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", response_class=FileResponse)
def read_index() -> FileResponse:
    index_file = STATIC_DIR / "index.html"
    return FileResponse(index_file)


@app.get("/api/health")
def health_check() -> dict:
    return {"status": "ok", "message": "FastAPI ChatGPT chatbot server is running."}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    try:
        # [수정] system_instruction과 settings도 함께 전달합니다.
        reply, used_demo_mode, model_used = generate_chat_reply(
            message=request.message,
            history=request.history,
            system_instruction=request.system_instruction,
            settings=request.settings,
        )

        return ChatResponse(
            reply=reply,
            used_demo_mode=used_demo_mode,
            model_used=model_used,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"챗봇 응답 생성 중 오류가 발생했습니다: {exc}",
        ) from exc