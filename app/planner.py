import json
import re
from typing import Protocol

from openai import OpenAI

from app.models import BuildBlueprint, FactoryIntake


class Planner(Protocol):
    def generate_blueprint(self, intake: FactoryIntake) -> BuildBlueprint:
        ...


class HeuristicPlanner:
    def __init__(self, model_name: str = "gpt-5.4") -> None:
        self.model_name = model_name

    def generate_blueprint(self, intake: FactoryIntake) -> BuildBlueprint:
        product_name = _make_product_name(intake.idea)
        return BuildBlueprint(
            product_name=product_name,
            summary=_shorten(intake.idea),
            target_users=intake.target_users,
            mvp_scope=intake.must_have_features,
            agent_roster=[
                {
                    "name": "Blueprint Planner",
                    "role": "planner",
                    "goal": f"{product_name}의 문제 정의와 승인 요청 초안을 만든다.",
                    "desired_skills": ["planning", "requirements"],
                },
                {
                    "name": "Build Captain",
                    "role": "builder",
                    "goal": f"{product_name}의 구현 실행 에이전트 구성을 설계한다.",
                    "desired_skills": ["implementation", "delivery"],
                },
                {
                    "name": "QA Sentinel",
                    "role": "qa",
                    "goal": f"{product_name}의 검증 기준과 정합성 게이트를 점검한다.",
                    "desired_skills": ["testing", "quality"],
                },
            ],
            verification_checks=[
                "요구사항 검증",
                "청사진 생성",
                "승인 요청 생성",
                "에이전트 고용 요청",
                "대시보드 조회",
            ],
            chosen_model=self.model_name,
        )


class OpenAIPlanner:
    def __init__(
        self,
        api_key: str,
        model_name: str = "gpt-5.4",
        reasoning_effort: str = "medium",
        client: object | None = None,
    ) -> None:
        self.api_key = api_key
        self.model_name = model_name
        self.reasoning_effort = reasoning_effort
        self.client = client or OpenAI(api_key=api_key)

    def generate_blueprint(self, intake: FactoryIntake) -> BuildBlueprint:
        response = self.client.responses.create(
            model=self.model_name,
            reasoning={"effort": self.reasoning_effort},
            input=[
                {
                    "role": "system",
                    "content": (
                        "You turn a non-technical software request into a concise JSON blueprint. "
                        "Return JSON only with keys: product_name, summary, target_users, "
                        "mvp_scope, agent_roster, verification_checks. "
                        "agent_roster must contain planner, builder, qa roles."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "idea": intake.idea,
                            "target_users": intake.target_users,
                            "must_have_features": intake.must_have_features,
                            "constraints": intake.constraints,
                            "github_visibility": intake.github_visibility,
                            "onboarding_profile": (
                                intake.onboarding_profile.model_dump(mode="json")
                                if intake.onboarding_profile
                                else None
                            ),
                        },
                        ensure_ascii=False,
                    ),
                },
            ],
        )
        payload = _parse_json_block(response.output_text)
        payload["chosen_model"] = self.model_name
        return BuildBlueprint.model_validate(payload)


def _make_product_name(idea: str) -> str:
    tokens = re.findall(r"[A-Za-z0-9가-힣]+", idea)
    if not tokens:
        return "Paperclip Factory"
    chosen = tokens[:3]
    return " ".join(word[:1].upper() + word[1:] for word in chosen)


def _shorten(text: str, limit: int = 180) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= limit:
        return cleaned
    return f"{cleaned[: limit - 1].rstrip()}…"


def _parse_json_block(output_text: str) -> dict:
    candidate = output_text.strip()
    if candidate.startswith("```"):
        candidate = re.sub(r"^```(?:json)?\s*", "", candidate)
        candidate = re.sub(r"\s*```$", "", candidate)
    return json.loads(candidate)
