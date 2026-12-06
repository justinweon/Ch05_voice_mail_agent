import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from schema import Draft
from state import VoiceMailState

load_dotenv()
llm = init_chat_model("google_genai:gemini-3.5-flash", api_key=os.getenv("GEMINI_API_KEY"))
writer = llm.with_structured_output(Draft)

def refine_draft(state: VoiceMailState) -> dict:
    prompt = f"""너는 업무 메일 작성자야. 검수자의 피드백을 반영해서 메일을 고쳐 써.
원문에 없는 내용은 지어내지 마.
[음성 원문] {state["transcript"]}
[수신자] {state["recipient_name"]}
[마감일] {state.get("deadline_display") or "없음"}
[검수 피드백] {state["feedback"]}
[현재 제목] {state["subject"]}
[현재 본문]
{state["body"]}"""
    d = writer.invoke(prompt)
    count = state.get("iteration_count", 0) + 1
    print(f"✏️ 보완 {count}회차")
    return {"subject": d.subject, "body": d.body, "iteration_count": count}