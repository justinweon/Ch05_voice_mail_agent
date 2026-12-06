# 조립
from langgraph.graph import StateGraph, START, END
from state import VoiceMailState
from audio import process_audio
from contacts import sync_contacts
from critique import critique_draft
from refine import refine_draft
from mailer import send_email

def route_after_contacts(state: VoiceMailState) -> str:
    return "critique_draft" if state["status"] == "draft_created" else END

def route_after_critique(state: VoiceMailState) -> str:
    if state["status"] == "ready_to_send":
        return "send_email"
    if state["status"] == "refining":
        return "refine_draft"
    return END

builder = StateGraph(VoiceMailState)
for name, fn in [("process_audio", process_audio), ("sync_contacts", sync_contacts),
                 ("critique_draft", critique_draft), ("refine_draft", refine_draft),
                 ("send_email", send_email)]:
    builder.add_node(name, fn)

builder.add_edge(START, "process_audio")
builder.add_edge("process_audio", "sync_contacts")
builder.add_conditional_edges("sync_contacts", route_after_contacts, ["critique_draft", END])
builder.add_conditional_edges("critique_draft", route_after_critique, ["send_email", "refine_draft", END])
builder.add_edge("refine_draft", "critique_draft")
builder.add_edge("send_email", END)