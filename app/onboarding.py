import json
import re
from typing import Protocol

from openai import OpenAI

from app.models import OnboardingPrefillRequest, OnboardingPrefillResponse

PERSONA_TARGETS = {
    "solo-founder": "아이디어를 빠르게 검증하고 싶은 1인 창업자와 초기 운영자",
    "ops-manager": "반복 요청과 승인 플로우를 줄이고 싶은 운영 매니저와 팀 리드",
    "creator": "콘텐츠·커뮤니티·팬 경험을 빠르게 출시하려는 크리에이터 팀",
    "agency": "클라이언트별 워크플로를 표준화하고 싶은 에이전시 운영팀",
    "team-lead": "내부 툴과 실험 프로젝트를 빠르게 검증하려는 팀 리드",
}

INTENT_FEATURES = {
    "launch-product": ["AI 요구사항 정리", "베타 온보딩 플로우", "출시 체크리스트"],
    "automate-workflow": ["AI 요청 분류", "자동 작업 생성", "승인 큐"],
    "internal-tool": ["업무 폼 생성", "내부 권한별 화면", "운영 로그 보드"],
    "client-delivery": ["클라이언트별 워크스페이스", "상태 공유 보드", "리뷰 요청 자동화"],
}

INTENT_LABELS = {
    "launch-product": "제품 출시",
    "automate-workflow": "운영 자동화",
    "internal-tool": "내부 툴 구축",
    "client-delivery": "클라이언트 납품",
}

VIBE_PREFIX = {
    "premium": "프리미엄 감도의",
    "bold": "에너지 있는",
    "minimal": "군더더기 없는",
    "playful": "가볍고 친근한",
}

LAUNCH_CONSTRAINTS = {
    "this-week": ["이번 주 내 데모 가능한 범위로 MVP를 제한", "핵심 흐름 한두 개만 우선 출시"],
    "this-month": ["한 달 내 출시 가능하도록 범위를 통제", "핵심 자동화 시나리오에 집중"],
    "research-first": [
        "가설 검증과 사용자 인터뷰용 경험에 집중",
        "지표 수집 가능한 프로토타입부터 구성",
    ],
}


class PrefillGenerator(Protocol):
    def suggest(self, request: OnboardingPrefillRequest) -> OnboardingPrefillResponse:
        ...


class HeuristicOnboardingPrefill:
    def __init__(self, model_name: str = "gpt-5.4") -> None:
        self.model_name = model_name

    def suggest(self, request: OnboardingPrefillRequest) -> OnboardingPrefillResponse:
        product_name = _make_product_name(request.idea)
        features = INTENT_FEATURES[request.intent] + ["진행 상태 대시보드"]
        constraints = LAUNCH_CONSTRAINTS[request.launch_speed] + ["AI 제안은 사용자가 검토 후 확정"]
        return OnboardingPrefillResponse(
            product_name=product_name,
            hero_summary=(
                f"{VIBE_PREFIX[request.vibe]} "
                f"{INTENT_LABELS[request.intent]} 경험을 위한 AI 런치 패드"
            ),
            target_users=PERSONA_TARGETS[request.persona],
            must_have_features=features[:4],
            constraints=constraints[:3],
        )


class OpenAIOnboardingPrefill:
    def __init__(
        self,
        api_key: str,
        model_name: str = "gpt-5.4",
        client: object | None = None,
    ) -> None:
        self.api_key = api_key
        self.model_name = model_name
        self.client = client or OpenAI(api_key=api_key)

    def suggest(self, request: OnboardingPrefillRequest) -> OnboardingPrefillResponse:
        response = self.client.responses.create(
            model=self.model_name,
            input=[
                {
                    "role": "system",
                    "content": (
                        "Create a concise onboarding prefill JSON for a non-technical builder. "
                        "Return JSON only with keys: product_name, hero_summary, target_users, "
                        "must_have_features, constraints."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(request.model_dump(mode="json"), ensure_ascii=False),
                },
            ],
        )
        payload = _parse_json_block(response.output_text)
        return OnboardingPrefillResponse.model_validate(payload)


def _make_product_name(idea: str) -> str:
    tokens = re.findall(r"[A-Za-z0-9가-힣]+", idea)
    if not tokens:
        return "Launch Orbit"
    chosen = tokens[:2]
    return " ".join(word[:1].upper() + word[1:] for word in chosen)


def _parse_json_block(output_text: str) -> dict:
    candidate = output_text.strip()
    if candidate.startswith("```"):
        candidate = re.sub(r"^```(?:json)?\s*", "", candidate)
        candidate = re.sub(r"\s*```$", "", candidate)
    return json.loads(candidate)
