from fastapi.testclient import TestClient

from app.main import create_app


class FakeService:
    def __init__(self, run, prefill):
        self.run = run
        self.prefill = prefill

    def process_intake(self, intake):
        return self.run

    def list_runs(self):
        return [self.run]

    def suggest_prefill(self, request):
        return self.prefill


def test_api_request_endpoint_returns_serialized_run(sample_run, sample_prefill):
    client = TestClient(create_app(service=FakeService(sample_run, sample_prefill)))

    response = client.post(
        "/api/requests",
        json={
            "idea": sample_run.intake.idea,
            "target_users": sample_run.intake.target_users,
            "must_have_features": sample_run.intake.must_have_features,
            "constraints": sample_run.intake.constraints,
            "github_visibility": sample_run.intake.github_visibility,
        },
    )

    assert response.status_code == 201
    assert response.json()["blueprint"]["product_name"] == "Factory Forge"
    assert response.json()["verification_gate"]["approval"]["status"] == "passed"


def test_prefill_endpoint_returns_ai_suggestions(
    sample_run,
    sample_prefill,
    sample_prefill_request,
):
    client = TestClient(create_app(service=FakeService(sample_run, sample_prefill)))

    response = client.post(
        "/api/onboarding/prefill",
        json=sample_prefill_request.model_dump(),
    )

    assert response.status_code == 200
    assert response.json()["product_name"] == "Ops Orbit"
    assert response.json()["must_have_features"][0] == "AI 요청 분류"


def test_index_sets_security_headers(sample_run, sample_prefill):
    client = TestClient(create_app(service=FakeService(sample_run, sample_prefill)))

    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["x-content-type-options"] == "nosniff"
    assert "content-security-policy" in response.headers


def test_factory_form_renders_result_card(sample_run, sample_prefill):
    client = TestClient(create_app(service=FakeService(sample_run, sample_prefill)))

    response = client.post(
        "/factory",
        data={
            "idea": sample_run.intake.idea,
            "target_users": sample_run.intake.target_users,
            "must_have_features": "\n".join(sample_run.intake.must_have_features),
            "constraints": "\n".join(sample_run.intake.constraints),
            "github_visibility": sample_run.intake.github_visibility,
        },
    )

    assert response.status_code == 200
    assert "Factory Forge" in response.text
    assert "오케스트레이션 상태" in response.text


def test_factory_form_with_onboarding_profile(sample_run, sample_prefill):
    client = TestClient(create_app(service=FakeService(sample_run, sample_prefill)))

    response = client.post(
        "/factory",
        data={
            "idea": sample_run.intake.idea,
            "target_users": sample_run.intake.target_users,
            "must_have_features": "\n".join(sample_run.intake.must_have_features),
            "constraints": "\n".join(sample_run.intake.constraints),
            "github_visibility": sample_run.intake.github_visibility,
            "persona": "solo-founder",
            "intent": "launch-product",
            "vibe": "premium",
            "launch_speed": "this-week",
        },
    )

    assert response.status_code == 200
    assert "Factory Forge" in response.text


def test_factory_form_validation_error_renders_422(sample_run, sample_prefill):
    client = TestClient(create_app(service=FakeService(sample_run, sample_prefill)))

    response = client.post(
        "/factory",
        data={
            "idea": "이 아이디어는 유효하지만 기능 목록이 비어 실패합니다",
            "target_users": "사용자",
            "must_have_features": "   \n   ",
            "github_visibility": "public",
        },
    )

    assert response.status_code == 422
    assert "text/html" in response.headers["content-type"]


def test_factory_form_validation_error_preserves_form_state(sample_run, sample_prefill):
    client = TestClient(create_app(service=FakeService(sample_run, sample_prefill)))

    response = client.post(
        "/factory",
        data={
            "idea": "운영 요청 자동화를 위한 제품 콘셉트를 더 정교하게 만들고 싶습니다",
            "target_users": "운영팀과 승인자",
            "must_have_features": "   \n   ",
            "constraints": "초기 범위 유지",
            "github_visibility": "private",
            "persona": "ops-manager",
            "intent": "automate-workflow",
            "vibe": "premium",
            "launch_speed": "this-month",
        },
    )

    assert response.status_code == 422
    assert 'data-initial-step="2"' in response.text
    assert "운영 요청 자동화를 위한 제품 콘셉트를 더 정교하게 만들고 싶습니다" in response.text
    assert 'value="ops-manager"' in response.text
    assert '<option value="private" selected>' in response.text


def test_factory_form_renders_structured_orchestration_status(sample_run, sample_prefill):
    client = TestClient(create_app(service=FakeService(sample_run, sample_prefill)))

    response = client.post(
        "/factory",
        data={
            "idea": sample_run.intake.idea,
            "target_users": sample_run.intake.target_users,
            "must_have_features": "\n".join(sample_run.intake.must_have_features),
            "constraints": "\n".join(sample_run.intake.constraints),
            "github_visibility": sample_run.intake.github_visibility,
        },
    )

    assert response.status_code == 200
    assert "오케스트레이션 상태" in response.text
    assert "app-123" in response.text
    assert "라이브 Paperclip 연결됨" in response.text
    assert "planner · pending_approval" in response.text
    assert "청사진 생성 완료" in response.text
    assert "Approval, Agent hires, Dashboard 상태를 바로 확인하세요." in response.text
    assert 'data-result-ready="true"' in response.text
    assert "방금 완료된 일" in response.text
    assert "다음으로 볼 것" in response.text


def test_index_renders_submit_feedback_hooks(sample_run, sample_prefill):
    client = TestClient(create_app(service=FakeService(sample_run, sample_prefill)))

    response = client.get("/")

    assert response.status_code == 200
    assert "data-submit-button" in response.text
    assert "data-submit-feedback" in response.text
    assert 'data-result-ready="false"' in response.text


def test_index_formats_recent_run_timestamps(sample_run, sample_prefill):
    client = TestClient(create_app(service=FakeService(sample_run, sample_prefill)))

    response = client.get("/")

    assert response.status_code == 200
    assert "2026-04-01 00:00" in response.text
    assert "2026-04-01 00:00:00+00:00" not in response.text
