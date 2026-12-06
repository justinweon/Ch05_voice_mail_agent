from typing import Literal, TypedDict

Status = Literal[
    "processing","recipient_not_found", "draft_created", "refining", "ready_to_send", "needs_human_review", "sent", "failed"
]

class VoiceMailState(TypedDict):
    audio_path : str
    audio_path: str          # 업로드된 음성 파일 위치
    thread_id: str           # 이번 작업의 번호표
    transcript: str          # 음성을 글로 옮긴 원문
    recipient_name: str      # 받는 사람 이름
    recipient_email: str     # 받는 사람 이메일
    request: str             # 요청 내용
    deadline_raw: str        # 마감일 원문 ("다음 주 금요일")
    deadline_iso: str        # 컴퓨터용 날짜 ("2026-12-11")
    deadline_display: str    # 사람용 날짜 ("12월 11일(금)")
    subject: str             # 메일 제목
    body: str                # 메일 본문
    quality_score: int       # 품질 점수 1~5
    feedback: str            # 채점 피드백
    iteration_count: int     # 보완 횟수
    status: Status           # 지금 어느 상태인지