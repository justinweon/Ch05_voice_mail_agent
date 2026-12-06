#AI가 답면을 작성할 때 맞출 형식

from typing import Optional
from pydantic import BaseModel, Field

class MailInfo(BaseModel):
    transcript: str = Field(description="음성을 들리는 대로 옮긴 원문")
    recipient_name: str = Field(description="수신자")
    mentioned_email: Optional[str]=Field(None, description = "언급된 이메일 주소. 없으면 null")
    request: str = Field(description = "요청 한 문장")
    deadline_raw: Optional[str] = Field(None, description = "말한 그대로 마감일, 없으면 null")
    subject: str = Field(description = "업무 메일 제목")
    body : str = Field(description = "정중한 한국어 업무 메일 본문")

class Deadline(BaseModel):
    iso: Optional[str] = Field(None, description="YYYY-MM-DD. 시간이 말해졌을 때만 YYYY-MM-DDTHH:MM. 알 수 없으면 null")
    is_ambiguous: bool = Field(description="날짜가 불분명하거나 여러 가지로 해석되면 true")

#채점 스키마
class Critique(BaseModel):
    recipient_score: int = Field(ge=1, le=5, description="수신자 이름·호칭이 정확하고 적절한가")
    request_score: int = Field(ge=1, le=5, description="원문의 요청 내용이 빠짐없이 정확히 담겼는가")
    deadline_score: int = Field(ge=1, le=5, description="마감일이 원문과 일치하고 명확한가. 원문에 마감일이 없으면 5")
    format_score: int = Field(ge=1, le=5, description="인사·본문·맺음말을 갖춘 정중한 한국어 업무 메일인가")
    feedback: str = Field(description="점수를 올리려면 무엇을 고쳐야 하는지 구체적으로. 문제없으면 '없음'")

class Draft(BaseModel):
    subject: str = Field(description="고친 메일 제목")
    body: str = Field(description="고친 메일 본문 전체")