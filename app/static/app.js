// app/static/app.js
// ------------------------------------------------------------
// [수정] 문맥 유지, System Instruction, 모델 파라미터 설정 기능 추가
// ------------------------------------------------------------

// ── DOM 요소 참조 ──
const chatIcon = document.getElementById("chatIcon");
const chatModal = document.getElementById("chatModal");
const closeChat = document.getElementById("closeChat");
const chatMessages = document.getElementById("chatMessages");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");

// [추가] 설정 패널 관련 요소
const toggleSettings = document.getElementById("toggleSettings");
const settingsPanel = document.getElementById("settingsPanel");
const clearChat = document.getElementById("clearChat");

// [추가] 설정 입력 요소
const systemInstruction = document.getElementById("systemInstruction");
const modelSelect = document.getElementById("modelSelect");
const temperatureRange = document.getElementById("temperatureRange");
const temperatureValue = document.getElementById("temperatureValue");
const topPRange = document.getElementById("topPRange");
const topPValue = document.getElementById("topPValue");
const maxTokensInput = document.getElementById("maxTokensInput");

// ── 대화 기록 ──
// 이전 대화 내역을 저장합니다. 서버에 전달하여 문맥을 유지합니다.
const history = [];

// ── 챗봇 열기/닫기 ──
chatIcon.addEventListener("click", () => {
    chatModal.classList.remove("hidden");
    messageInput.focus();
});

closeChat.addEventListener("click", () => {
    chatModal.classList.add("hidden");
});

// ── [추가] 설정 패널 토글 ──
toggleSettings.addEventListener("click", () => {
    settingsPanel.classList.toggle("hidden");
});

// ── [추가] Temperature 슬라이더 값 표시 ──
temperatureRange.addEventListener("input", () => {
    temperatureValue.textContent = temperatureRange.value;
});

// ── [추가] Top P 슬라이더 값 표시 ──
topPRange.addEventListener("input", () => {
    topPValue.textContent = topPRange.value;
});

// ── [추가] 대화 초기화 ──
clearChat.addEventListener("click", () => {
    if (confirm("대화 기록을 모두 삭제하시겠습니까?")) {
        // 대화 기록 배열 초기화
        history.length = 0;
        // 화면의 모든 메시지 제거
        chatMessages.innerHTML = "";
        // 초기화 완료 메시지 표시
        addMessage("assistant", "대화가 초기화되었습니다. 새로운 질문을 입력하세요.");
    }
});

// ── 메시지 말풍선 추가 ──
function addMessage(role, content) {
    const messageElement = document.createElement("div");
    messageElement.className = `message ${role}`;
    messageElement.textContent = content;
    chatMessages.appendChild(messageElement);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// ── [추가] 현재 설정값 읽기 ──
function getSettings() {
    return {
        model: modelSelect.value,
        temperature: parseFloat(temperatureRange.value),
        top_p: parseFloat(topPRange.value),
        max_output_tokens: parseInt(maxTokensInput.value) || null,
    };
}

// ── [추가] 현재 System Instruction 읽기 ──
function getSystemInstruction() {
    const value = systemInstruction.value.trim();
    return value || null; // 비어 있으면 null (서버 기본값 사용)
}

// ── 메시지 전송 ──
chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const message = messageInput.value.trim();
    if (!message) return;

    // 사용자 메시지를 화면에 출력
    addMessage("user", message);

    // 대화 기록에 사용자 메시지 저장 (문맥 유지)
    history.push({ role: "user", content: message });

    messageInput.value = "";

    // 로딩 메시지 표시
    addMessage("assistant", "답변을 생성하는 중입니다...");
    const loadingMessage = chatMessages.lastElementChild;

    try {
        // [수정] system_instruction과 settings를 함께 전송
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                message: message,
                history: history.slice(0, -1), // 현재 메시지 제외한 이전 기록
                system_instruction: getSystemInstruction(),
                settings: getSettings(),
            }),
        });

        if (!response.ok) {
            throw new Error(`서버 오류: ${response.status}`);
        }

        const data = await response.json();

        // 로딩 메시지를 실제 답변으로 교체
        loadingMessage.textContent = data.reply;

        // 대화 기록에 챗봇 답변 저장 (다음 질문의 문맥으로 사용)
        history.push({ role: "assistant", content: data.reply });

    } catch (error) {
        loadingMessage.textContent = `오류가 발생했습니다. ${error.message}`;
    }
});