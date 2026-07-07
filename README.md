# FastAPI ChatGPT 챗봇 앱 프로젝트 구현 실습

### 기존 Chatbot에 다음 기능 추가
- 이전 대화 기록을 포함한 문맥 유지
- System Instruction 설정 
- model, temperature, top_p, max_output_tokens 설정 


## 1. 프로젝트 특징

- FastAPI로 백엔드 API 구현
- `/api/chat` 엔드포인트로 ChatGPT 응답 처리
- API 키를 프론트엔드 코드에 직접 넣지 않도록 `.env` 사용
- HTML/CSS/JavaScript 기반 floating chatbot UI 구현
- API 키가 없을 때도 화면 테스트가 가능한 데모 모드 제공
- Swagger 문서 자동 제공
- **이전 대화 기록을 포함한 문맥 유지 기능**
- **System Instruction 커스텀 설정 기능**
- **모델 파라미터(model, temperature, top_p, max_output_tokens) 실시간 설정 기능**

## 2. 프로젝트 구조

```text
fastapi_chatgpt_chatbot_project/
├─ app/
│  ├─ main.py                         # FastAPI 실행 파일
│  ├─ schemas.py                      # 요청/응답 데이터 모델
│  ├─ services/
│  │  └─ openai_service.py            # OpenAI API 호출 서비스
│  └─ static/
│     ├─ index.html                   # 챗봇 메인 화면
│     ├─ style.css                    # 챗봇 UI 스타일
│     └─ app.js                       # 챗봇 프론트엔드 동작
├─ .env.example                       # 환경 변수 예시
├─ .gitignore                         # Git 제외 파일 목록
├─ requirements.txt                   # 설치 패키지 목록
├─ run.bat                            # Windows 실행 스크립트
└─ README.md                          # 프로젝트 설명서
```

## 3. 실행 방법

### 3-1. 프로젝트 폴더로 이동

```bash
cd fastapi_chatgpt_chatbot_project
```

### 3-2. 가상환경 생성

```bash
python -m venv .venv
```

### 3-3. 가상환경 활성화

Windows CMD:

```bash
.venv\Scripts\activate
```

PowerShell:

```bash
.venv\Scripts\Activate.ps1
```

### 3-4. 패키지 설치

```bash
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

### 3-5. 환경 변수 파일 생성

`.env.example` 파일을 복사하여 `.env` 파일을 만듭니다.

```bash
copy .env.example .env
```

`.env` 파일을 열고 OpenAI API 키를 입력합니다.

```env
OPENAI_API_KEY=sk-본인의_API_키
OPENAI_MODEL=gpt-4o-mini
```

API 키를 입력하지 않으면 데모 모드로 실행됩니다.

### 3-6. 서버 실행

```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

또는 Windows에서 다음 파일을 실행합니다.

```bash
run.bat
```

## 4. 접속 주소

챗봇 화면:

```text
http://127.0.0.1:8000
```

Swagger API 문서:

```text
http://127.0.0.1:8000/docs
```

서버 상태 확인:

```text
http://127.0.0.1:8000/api/health
```

## 5. 추가 기능 사용 방법

### 5-1. 문맥 유지 (대화 기록)

챗봇은 이전 대화 내역을 서버에 함께 전송하여 문맥을 이어서 답변합니다. 예를 들어 "FastAPI가 뭐야?"라고 물은 뒤 "그것의 장점은?"이라고 질문하면 FastAPI에 대한 장점을 답변합니다.

대화를 새로 시작하려면 챗봇 헤더의 🗑️ 버튼을 클릭하여 대화 기록을 초기화합니다.

### 5-2. System Instruction

챗봇 헤더의 ⚙️ 버튼을 클릭하면 설정 패널이 열립니다. 상단의 System Instruction 텍스트 영역에서 챗봇의 역할과 답변 스타일을 자유롭게 지정할 수 있습니다.

입력 예시:

```text
너는 파이썬 전문가 AI이다. 모든 질문에 코드 예시와 함께 설명해라.
```

```text
너는 영어 회화 튜터이다. 사용자의 한국어 질문을 영어로 번역한 뒤 문법을 설명해라.
```

비워두면 기본 시스템 인스트럭션이 적용됩니다.

### 5-3. 모델 파라미터 설정

설정 패널에서 다음 4가지 파라미터를 조절할 수 있습니다.

| 파라미터 | 설명 | 범위                                              | 기본값 |
|---|---|-------------------------------------------------|---|
| Model | 사용할 OpenAI 모델 | gpt-4o-mini, gpt-4o, gpt-4.1-mini, gpt-4.1-nano | gpt-4o-mini |
| Temperature | 답변의 창의성 정도 | 0.0 ~ 1.0                                       | 0.7 |
| Top P | 핵 샘플링 확률 | 0.0 ~ 1.0                                       | 1.0 |
| Max Output Tokens | 응답 최대 토큰 수 | 1 ~ 16384                                       | 2048 |

설정을 변경하면 다음 메시지부터 적용됩니다.

## 6. Swagger 테스트 방법

1. 브라우저에서 `http://127.0.0.1:8000/docs` 접속
2. `POST /api/chat` 클릭
3. `Try it out` 클릭
4. Request body에 아래 예시 입력

기본 요청:

```json
{
  "message": "FastAPI가 무엇인지 설명해줘",
  "history": []
}
```

System Instruction과 모델 설정을 포함한 요청:

```json
{
  "message": "파이썬 리스트 컴프리헨션을 알려줘",
  "history": [],
  "system_instruction": "너는 파이썬 전문가이다. 코드 예시를 반드시 포함하여 설명해라.",
  "settings": {
    "model": "gpt-4o-mini",
    "temperature": 0.5,
    "top_p": 0.9,
    "max_output_tokens": 1024
  }
}
```

문맥 유지를 포함한 요청 (이전 대화 기록 전달):

```json
{
  "message": "그것의 장점은 뭐야?",
  "history": [
    { "role": "user", "content": "FastAPI가 뭐야?" },
    { "role": "assistant", "content": "FastAPI는 파이썬 기반의 고성능 웹 API 프레임워크입니다." }
  ]
}
```

5. `Execute` 클릭
6. `reply` 값으로 챗봇 답변 확인

## 7. 중요한 보안 수정 사항

제공된 기존 React 코드에는 OpenAI API 키가 프론트엔드 JavaScript 안에 직접 작성되어 있었습니다. 프론트엔드 코드는 브라우저에서 누구나 확인할 수 있으므로 API 키를 넣으면 안 됩니다.

이 프로젝트에서는 API 키를 `.env` 파일에 저장하고, FastAPI 서버에서만 읽도록 수정했습니다. `.env` 파일은 `.gitignore`에 포함되어 GitHub에 올라가지 않도록 설정했습니다.

## 8. GitHub 업로드 명령

```bash
git init
git add .
git commit -m "Initial FastAPI ChatGPT chatbot project"
git branch -M main
git remote add origin 본인_깃허브_저장소_URL
git push -u origin main
```