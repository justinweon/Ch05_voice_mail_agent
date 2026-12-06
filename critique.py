import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from schema import Critique
from state import VoiceMailState

load_dotenv()
llm = init_chat_model("google_genai:gemini-3.5-flash", api_key=os.getenv("GEMINI_API_KEY"))
critic = llm.with_structured_output(Critique)

def critique_draft(state: VoiceMailState) -> dict:
    prompt = f"""너는 깐깐한 업무 메일 검수자야. 음성 원문과 메일 초안을 비교해서 채점해.
[음성 원문] {state["transcript"]}
[수신자] {state["recipient_name"]}
[마감일] {state.get("deadline_display") or "없음"}
[제목] {state["subject"]}
[본문]
{state["body"]}"""
    c = critic.invoke(prompt)

    score = min(c.recipient_score, c.request_score, c.deadline_score, c.format_score)
    count = state.get("iteration_count", 0)

    if score >= 4:
        status = "ready_to_send"
    elif count >= 2:
        status = "needs_human_review"
    else:
        status = "refining"

    print(f"🔍 수신자 {c.recipient_score} / 요청 {c.request_score} / "
          f"마감 {c.deadline_score} / 형식 {c.format_score} → 최종 {score}점")
    return {"quality_score": score, "feedback": c.feedback, "status": status}