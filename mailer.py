import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv
from state import VoiceMailState

load_dotenv()
GMAIL = os.getenv("GMAIL_ADDRESS")
APP_PW = os.getenv("GMAIL_APP_PASSWORD")

def is_test_address(email: str) -> bool:
    local, domain = GMAIL.split("@")
    return email == GMAIL or (email.startswith(local + "+") and email.endswith("@" + domain))

def send_email(state: VoiceMailState) -> dict:
    to = state["recipient_email"]
    if not is_test_address(to):
        print("🛑 테스트 주소가 아니라서 발송 안 함:", to)
        return {"status": "failed"}

    msg = EmailMessage()
    msg["From"] = GMAIL
    msg["To"] = to
    msg["Subject"] = state["subject"]
    msg.set_content(state["body"])

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(GMAIL, APP_PW)
            smtp.send_message(msg)
    except Exception as e:
        print("❌ 발송 실패:", e)
        return {"status": "failed"}

    print("📧 발송 완료 →", to)
    return {"status": "sent"}