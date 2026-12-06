import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from schema import Deadline

load_dotenv()
KST = timezone(timedelta(hours=9))
WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]

llm = init_chat_model("google_genai:gemini-3.5-flash", api_key=os.getenv("GEMINI_API_KEY"))
resolver = llm.with_structured_output(Deadline)

def to_display(iso: str) -> str:
    dt = datetime.fromisoformat(iso)
    text = f"{dt.month}월 {dt.day}일({WEEKDAYS[dt.weekday()]})"
    if "T" in iso:
        text += f" {dt.hour:02d}:{dt.minute:02d}"
    return text

#변환함수

def convert_deadline(raw: str | None) -> dict:
    if not raw:
        return {"iso": None, "display": None, "ambiguous": False}

    today = datetime.now(KST)
    prompt = (
        f"오늘은 {today:%Y-%m-%d} {WEEKDAYS[today.weekday()]}요일, 한국 시간 기준이야.\n"
        f"'{raw}'를 실제 날짜로 바꿔줘. 시간이 언급되지 않았으면 시간을 만들지 마."
    )
    result = resolver.invoke(prompt)

    if result.is_ambiguous or not result.iso:
        return {"iso": None, "display": None, "ambiguous": True}
    return {"iso": result.iso, "display": to_display(result.iso), "ambiguous": False}