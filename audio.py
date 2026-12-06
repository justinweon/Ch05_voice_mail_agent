import base64
import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from schema import MailInfo
from deadline import convert_deadline
from state import VoiceMailState

load_dotenv()
llm = init_chat_model("google_genai:gemini-3.5-flash", api_key=os.getenv("GEMINI_API_KEY"))
extractor = llm.with_structured_output(MailInfo)

def process_audio(state: VoiceMailState) -> dict:
    path = state["audio_path"]
    mime = "audio/mp3" if path.endswith(".mp3") else "audio/wav"
    with open(path, "rb") as f:
        audio_b64 = base64.b64encode(f.read()).decode("utf-8")
    info = extractor.invoke([HumanMessage(content=[
        {"type": "text", "text": "이 한국어 음성을 듣고 업무 메일 정보를 추출해줘."},
        {"type": "audio", "base64": audio_b64, "mime_type": mime},
    ])])
    d = convert_deadline(info.deadline_raw)
    return {
        "transcript": info.transcript, "recipient_name": info.recipient_name,
        "recipient_email": info.mentioned_email, "request": info.request,
        "deadline_raw": info.deadline_raw, "deadline_iso": d["iso"],
        "deadline_display": d["display"], "subject": info.subject, "body": info.body,
        "iteration_count": 0, "status": "processing",
    }