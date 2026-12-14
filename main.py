import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from graph import builder


#개점준비
load_dotenv()
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
MAX_SIZE = 10 * 1024 * 1024  # 10MB

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with AsyncPostgresSaver.from_conn_string(os.getenv("DATABASE_URL")) as saver:
        await saver.setup()
        app.state.graph = builder.compile(checkpointer=saver)
        yield

app = FastAPI(lifespan=lifespan)

# 녹음 페이지: 브라우저에서 말하고 바로 아래 접수창구로 보낸다
@app.get("/")
async def record_page():
    return FileResponse(Path(__file__).parent / "static" / "record.html")

# 접수창구 
@app.post("/v1/voice-mail/process")
async def process(file: UploadFile = File(...)):
    ext = Path(file.filename).suffix.lower()
    if ext not in (".wav", ".mp3"):
        raise HTTPException(400, "wav 또는 mp3 파일만 올릴 수 있어요")
    data = await file.read()
    if len(data) > MAX_SIZE:
        raise HTTPException(400, "파일은 10MB 이하만 가능해요")

    thread_id = str(uuid.uuid4())
    path = UPLOAD_DIR / f"{thread_id}{ext}"
    path.write_bytes(data)

    config = {"configurable": {"thread_id": thread_id}}
    result = await app.state.graph.ainvoke({"audio_path": str(path), "thread_id": thread_id}, config)
    return {"thread_id": thread_id, "status": result["status"],
            "recipient_email": result.get("recipient_email"),
            "quality_score": result.get("quality_score"),
            "subject": result.get("subject"), "body": result.get("body")}

@app.get("/v1/voice-mail/{thread_id}/history")
async def history(thread_id: str):
    graph = app.state.graph
    config = {"configurable": {"thread_id": thread_id}}

    steps = []
    async for snap in graph.aget_state_history(config):
        steps.append({
            "step": snap.metadata.get("step"),
            "next": list(snap.next),
            "status": snap.values.get("status"),
            "quality_score": snap.values.get("quality_score"),
            "iteration_count": snap.values.get("iteration_count"),
            "created_at": snap.created_at,
        })
    if not steps:
        raise HTTPException(404, "해당 thread_id의 기록이 없어요")
    steps.reverse()

    final = (await graph.aget_state(config)).values
    keys = ["recipient_name", "recipient_email", "subject", "body", "quality_score", "feedback", "status"]
    return {"thread_id": thread_id, "final": {k: final.get(k) for k in keys}, "history": steps}


#서버켜기
if __name__ == "__main__":
    import asyncio
    import uvicorn

    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=8000))
    asyncio.run(server.serve(), loop_factory=asyncio.SelectorEventLoop)