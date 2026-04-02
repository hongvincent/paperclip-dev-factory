import json
from types import SimpleNamespace

from app.planner import HeuristicPlanner, OpenAIPlanner


def test_heuristic_planner_builds_expected_agent_roster(sample_intake):
    planner = HeuristicPlanner(model_name="gpt-5.4")

    blueprint = planner.generate_blueprint(sample_intake)

    assert blueprint.chosen_model == "gpt-5.4"
    assert blueprint.product_name
    assert blueprint.mvp_scope[:2] == sample_intake.must_have_features[:2]
    assert [agent.role for agent in blueprint.agent_roster] == ["planner", "builder", "qa"]


def test_openai_planner_parses_structured_json_response(sample_intake):
    payload = {
        "product_name": "Factory Forge",
        "summary": "비개발자 아이디어를 개발공장 워크플로로 변환합니다.",
        "target_users": sample_intake.target_users,
        "mvp_scope": sample_intake.must_have_features,
        "agent_roster": [
            {
                "name": "Blueprint Planner",
                "role": "planner",
                "goal": "청사진 설계",
                "desired_skills": ["planning"],
            },
            {
                "name": "Build Captain",
                "role": "builder",
                "goal": "빌드 실행",
                "desired_skills": ["implementation"],
            },
            {
                "name": "QA Sentinel",
                "role": "qa",
                "goal": "정합성 검증",
                "desired_skills": ["testing"],
            },
        ],
        "verification_checks": [
            "요구사항 검증",
            "청사진 생성",
            "승인 요청 생성",
            "에이전트 고용 요청",
        ],
    }

    class FakeResponses:
        def create(self, **kwargs):
            assert kwargs["model"] == "gpt-5.4"
            assert kwargs["reasoning"]["effort"] == "medium"
            return SimpleNamespace(output_text=json.dumps(payload))

    fake_client = SimpleNamespace(responses=FakeResponses())
    planner = OpenAIPlanner(
        api_key="test-key",
        model_name="gpt-5.4",
        reasoning_effort="medium",
        client=fake_client,
    )

    blueprint = planner.generate_blueprint(sample_intake)

    assert blueprint.product_name == "Factory Forge"
    assert blueprint.chosen_model == "gpt-5.4"
    assert blueprint.agent_roster[0].role == "planner"
