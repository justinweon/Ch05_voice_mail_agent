# 🎙️ 음성 비즈니스 메일 에이전트

한국어 음성 파일을 올리면 AI가 수신자·요청·마감일을 뽑아 업무 메일을 쓰고,
스스로 채점·보완한 뒤 기준을 통과하면 Gmail로 발송합니다. 모든 과정은 PostgreSQL에 기록됩니다.

✏️ 만든 이유: (예: LangGraph의 State·Node·Edge·루프를 직접 만들며 익히기 위해)

## 그래프 구조

```mermaid
graph TD
    START --> process_audio
    process_audio --> sync_contacts
    sync_contacts -->|수신자 없음/동명이인| END
    sync_contacts -->|이메일 찾음| critique_draft
    critique_draft -->|4점 이상| send_email
    critique_draft -->|3점 이하, 보완 2회 미만| refine_draft
    critique_draft -->|3점 이하, 보완 2회| END
    refine_draft --> critique_draft
    send_email --> END
```

| 노드 | 파일 | 하는 일 |
|---|---|---|
| process_audio | `audio.py` | 음성 → 전사·수신자·요청·마감일·초안 추출 |
| sync_contacts | `contacts.py` | 주소록에서 이메일 찾기 |
| critique_draft | `critique.py` | 4가지 기준 1~5점 채점 |
| refine_draft | `refine.py` | 피드백 반영해 고쳐 쓰기 |
| send_email | `mailer.py` | Gmail SMTP 발송 |

## 설계 결정과 이유

| 결정 | 이유 |
|---|---|
| State는 TypedDict, AI 출력은 Pydantic | 노드가 칸을 나눠 채우는 State는 가볍게, 틀리면 안 되는 AI 출력은 검사(ValidationError)로 막기 위해 |
| 최종 점수 = 4개 기준 중 최저점 | 형식이 좋아도 마감일이 틀리면 보내면 안 되므로 (가장 약한 고리 기준) |
| 보완 최대 2회 후 needs_human_review | 루프가 끝없이 돌지 않게 하는 종료 조건 |
| 날짜: 판단은 AI, 계산·표시는 코드 | "다음 주 금요일" 해석은 AI가, 요일·형식 변환은 코드가 더 정확하므로. 모호하면 지어내지 않음 |
| 날짜 변환을 추출과 분리 | 음성 없이 날짜만 따로 테스트하려고 (대신 AI 호출 1회 증가) |
| 동명이인·없음이면 발송 중단 | 엉뚱한 사람에게 메일이 가는 것을 막기 위해 |
| 테스트 주소 외 발송 차단 | 되돌릴 수 없는 발송을 코드에서 한 번 더 막는 안전장치 |
| AsyncPostgresSaver | 단계별 State를 저장해 history 조회·실패 원인 추적 가능 |

✏️ 가장 기억에 남는 결정과 이유: (내 말로 1~2줄)

## 실행 방법

1. `.env` 작성: `GEMINI_API_KEY`, `DATABASE_URL`, `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD`
2. 주소록 준비: `uv run python setup_contacts.py`
3. 서버 실행: `uv run python main.py` → http://127.0.0.1:8000/docs

| API | 설명 |
|---|---|
| `POST /v1/voice-mail/process` | 음성 업로드(.wav/.mp3, 10MB) → 처리 결과 + thread_id |
| `GET /v1/voice-mail/{thread_id}/history` | 단계별 실행 기록 + 최종 메일 |

## 분기 테스트 결과

| 경우 | 결과 status | 확인 |
|---|---|---|
| 수신자 1명 일치 | sent | ✅ 채점 5점 → 보완 없이 발송 |
| 수신자 없음 | recipient_not_found | ✅ 음성 인식이 이름을 "이용용"으로 들어 주소록에 없음 → 발송 중단 |
| 동명이인 | recipient_not_found | ✅ 채점 노드로 가지 않고 즉시 중단 (AI 호출 0회) |
| 저점수 루프 | sent | ✅ 1점 → 보완 1회 → 5점 → 발송 |

## 알게 된 점 / 개선할 점

- Gemini 무료 API는 하루 20회 제한. 실행 1번에 AI를 3~7번 호출해서 금방 소진됨
- 이름은 음성 인식이 틀리기 쉬움 → 수신자 확인 단계가 있으면 좋음
- 아직 미구현: 고정 메일 템플릿·발신자 이름, 마감일 모호 시 검토 필요 처리