import json
from types import SimpleNamespace

from app.onboarding import HeuristicOnboardingPrefill, OpenAIOnboardingPrefill


def test_heuristic_prefill_generates_editable_suggestions(sample_prefill_request):
    generator = HeuristicOnboardingPrefill(model_name="gpt-5.4")

    suggestion = generator.suggest(sample_prefill_request)

    assert suggestion.product_name
    assert suggestion.hero_summary
    assert len(suggestion.must_have_features) >= 3
    assert len(suggestion.constraints) >= 2


def test_openai_prefill_parses_structured_json_response(sample_prefill_request):
    payload = {
        "product_name": "Ops Orbit",
        "hero_summary": "운영팀을 위한 AI 워크플로 런치 패드",
        "target_users": "운영 매니저와 팀 리드",
        "must_have_features": ["AI 요청 분류", "승인 큐", "진행 현황 보드"],
        "constraints": ["초기 범위 유지", "민감 정보 검토 필요"],
    }

    class FakeResponses:
        def create(self, **kwargs):
            assert kwargs["model"] == "gpt-5.4"
            return SimpleNamespace(output_text=json.dumps(payload))

    fake_client = SimpleNamespace(responses=FakeResponses())
    generator = OpenAIOnboardingPrefill(
        api_key="test-key",
        model_name="gpt-5.4",
        client=fake_client,
    )

    suggestion = generator.suggest(sample_prefill_request)

    assert suggestion.product_name == "Ops Orbit"
    assert suggestion.must_have_features[0] == "AI 요청 분류"
