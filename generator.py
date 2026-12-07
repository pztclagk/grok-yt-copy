"""YouTube title / thumbnail / copy generator powered by Grok."""
from grok_client import chat_json

STYLES = {
    "curiosity": "호기심 유발형 — 결론을 숨기고 '왜?'를 남긴다",
    "benefit": "이득 강조형 — 시청자가 얻는 것을 숫자·구체어로 앞세운다",
    "warning": "경고·손실 회피형 — 놓치면 손해라는 긴장감을 준다",
    "story": "스토리형 — 인물·사건의 반전을 한 줄로 압축한다",
    "list": "리스트형 — 'N가지', 'TOP N'처럼 구조를 약속한다",
}

AUDIENCES = {
    "general": "일반 시청자",
    "senior": "50~70대 시니어 — 쉬운 단어, 큰 글씨용 짧은 문구, 과장·공포 조장 금지",
    "music": "음악·플레이리스트 청취자 — 분위기·상황·감정 키워드 중심",
    "economy": "경제·투자 관심층 — 숫자, 기업명, 인과관계 중심",
}

SYSTEM_PROMPT = """너는 한국어 유튜브 패키징(제목·썸네일·설명란) 전문 카피라이터다.
원칙:
- 낚시성 허위 금지: 영상 내용과 다른 약속을 하지 않는다.
- 제목은 공백 포함 40자 이내, 핵심 키워드는 앞 15자 안에.
- 썸네일 문구는 제목을 반복하지 않고 보완한다. 한 줄 4~10자, 최대 2줄.
- 이모지 남발 금지. 느낌표는 제목당 최대 1개.
- 반드시 지정된 JSON 스키마로만 답한다.
"""

SCHEMA_HINT = """다음 JSON 형식으로만 답하라:
{
  "titles": [{"text": "제목", "style": "스타일 키", "why": "효과 설명 한 줄"}],
  "thumbnails": [{"main": "큰 글씨 문구", "sub": "작은 보조 문구", "visual": "배경 이미지 구성 제안"}],
  "description": "설명란 첫 3줄 (검색 키워드 자연스럽게 포함)",
  "tags": ["태그1", "태그2"],
  "pinned_comment": "고정 댓글 문안"
}"""


def build_user_prompt(topic: str, audience: str = "general", styles=None,
                      count: int = 5, keywords: str = "", notes: str = "") -> str:
    styles = styles or list(STYLES.keys())
    style_lines = "\n".join(f"- {k}: {STYLES[k]}" for k in styles if k in STYLES)
    return f"""[영상 주제]
{topic}

[타깃 시청자]
{AUDIENCES.get(audience, AUDIENCES['general'])}

[사용할 제목 스타일]
{style_lines}

[필수 키워드]
{keywords or '(없음)'}

[추가 메모]
{notes or '(없음)'}

요청: 제목 {count}개(스타일을 고르게 섞어서), 썸네일 문구 3세트, 설명란, 태그 15개, 고정 댓글 1개.

{SCHEMA_HINT}"""


def generate(topic: str, audience: str = "general", styles=None, count: int = 5,
             keywords: str = "", notes: str = "", model: str | None = None) -> dict:
    if not topic.strip():
        raise ValueError("topic is required")
    prompt = build_user_prompt(topic, audience, styles, count, keywords, notes)
    return chat_json(SYSTEM_PROMPT, prompt, model=model)


def demo_result(topic: str) -> dict:
    """Offline sample output so the UI can be tried without an API key."""
    return {
        "titles": [
            {"text": f"{topic}, 아무도 말 안 해준 진짜 이유", "style": "curiosity", "why": "결론을 숨겨 클릭 유도"},
            {"text": f"{topic} 3가지만 알면 끝납니다", "style": "list", "why": "구조를 약속해 부담을 낮춤"},
            {"text": f"지금 {topic} 모르면 손해 봅니다", "style": "warning", "why": "손실 회피 심리 자극"},
        ],
        "thumbnails": [
            {"main": "이거 몰랐죠?", "sub": topic[:12], "visual": "놀란 표정 인물 + 대비 강한 단색 배경"},
            {"main": "딱 3가지", "sub": "5분 정리", "visual": "숫자 3 크게, 체크리스트 아이콘"},
            {"main": "늦기 전에", "sub": "꼭 확인", "visual": "모래시계, 붉은 경고 톤"},
        ],
        "description": f"{topic}에 대해 핵심만 정리했습니다.\n오늘 영상에서 꼭 알아야 할 포인트를 확인하세요.\n(데모 모드 출력 — API 키를 넣으면 Grok이 생성합니다)",
        "tags": [topic, "유튜브", "정리", "핵심요약"],
        "pinned_comment": "여러분은 어떻게 생각하시나요? 댓글로 알려주세요!",
    }
