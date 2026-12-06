import asyncio
import os
from dotenv import load_dotenv
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from graph import builder

load_dotenv()

BASE = {
    "request": "3분기 매출 보고서 송부",
    "deadline_raw": "다음 주 금요일", "deadline_iso": "2026-12-11",
    "deadline_display": "12월 11일(금)", "iteration_count": 0, "status": "processing",
}
GOOD = "{n} 팀장님, 안녕하세요.\n\n3분기 매출 보고서를 12월 11일(금)까지 송부해 주시면 감사하겠습니다.\n\n감사합니다."
CASES = {
    "1_매칭성공": {"recipient_name": "김민수", "subject": "[요청] 3분기 매출 보고서 송부 요청 (12/11 마감)",
                 "body": GOOD.format(n="김민수")},
    "2_동명이인": {"recipient_name": "이영희", "subject": "보고서", "body": "보고서 좀 보내"},
    "3_저점수루프": {"recipient_name": "박지은", "subject": "보고서", "body": "보고서 좀 보내"},
}

async def main():
    async with AsyncPostgresSaver.from_conn_string(os.getenv("DATABASE_URL")) as saver:
        graph = builder.compile(checkpointer=saver)
        for case, values in CASES.items():
            print(f"\n===== {case} =====")
            tid = f"test-{case}"
            config = {"configurable": {"thread_id": tid}}
            transcript = f"{values['recipient_name']} 팀장님께 다음 주 금요일까지 3분기 매출 보고서 보내달라고 메일 써줘"
            state = {**BASE, **values, "thread_id": tid, "transcript": transcript}

            await graph.aupdate_state(config, state, as_node="process_audio")
            result = await graph.ainvoke(None, config)
            print("➡️ status:", result["status"], "/ 보완 횟수:", result.get("iteration_count"))

asyncio.run(main(), loop_factory=asyncio.SelectorEventLoop)