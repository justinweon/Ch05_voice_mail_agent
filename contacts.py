import os
import psycopg
from dotenv import load_dotenv
from state import VoiceMailState

load_dotenv()

def sync_contacts(state: VoiceMailState) -> dict:
    name = state["recipient_name"]
    email = state.get("recipient_email")
    #with 블록으로 자동 commit
    with psycopg.connect(os.getenv("DATABASE_URL")) as conn:
        if email:
            conn.execute(
                "INSERT INTO contacts (name, email) VALUES (%s, %s) ON CONFLICT (email) DO NOTHING",
                (name, email),
            )
            return {"status": "draft_created"}

        rows = conn.execute("SELECT email FROM contacts WHERE name = %s", (name,)).fetchall()

    if len(rows) == 1:
        return {"recipient_email": rows[0][0], "status": "draft_created"}
    return {"recipient_email": None, "status": "recipient_not_found"}