import json

import httpx

from app.models import AgentHireResult, OrchestrationSummary
from app.paperclip import PaperclipOrchestrator


def test_orchestrator_returns_dry_run_when_paperclip_not_configured(
    sample_intake,
    sample_blueprint,
):
    orchestrator = PaperclipOrchestrator(
        base_url=None,
        company_id=None,
        agent_model="gpt-5.4-mini",
        workdir="/tmp/project",
    )

    result = orchestrator.orchestrate(sample_intake, sample_blueprint)

    assert result.dry_run is True
    assert "configured" in result.notes[0].lower()


def test_orchestrator_calls_approval_hire_and_dashboard_endpoints(sample_intake, sample_blueprint):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "POST" and request.url.path.endswith("/approvals"):
            body = json.loads(request.content)
            assert "details" in body
            return httpx.Response(201, json={"approval": {"id": "app-123"}})

        if request.method == "POST" and request.url.path.endswith("/agent-hires"):
            body = json.loads(request.content)
            assert body["adapterConfig"]["model"] == "gpt-5.4-mini"
            return httpx.Response(
                200,
                json={"agent": {"id": f"agent-{body['role']}", "status": "pending_approval"}},
            )

        if request.method == "GET" and request.url.path.endswith("/dashboard"):
            return httpx.Response(200, json={"taskCounts": {"todo": 3}, "agentCounts": {"idle": 2}})

        raise AssertionError(f"Unexpected request: {request.method} {request.url}")

    client = httpx.Client(
        transport=httpx.MockTransport(handler),
        base_url="https://paperclip.example",
    )
    orchestrator = PaperclipOrchestrator(
        base_url="https://paperclip.example",
        company_id="company-123",
        agent_model="gpt-5.4-mini",
        workdir="/tmp/project",
        http_client=client,
    )

    result = orchestrator.orchestrate(sample_intake, sample_blueprint)

    assert isinstance(result, OrchestrationSummary)
    assert result.dry_run is False
    assert result.approval_id == "app-123"
    assert result.dashboard_snapshot["taskCounts"]["todo"] == 3
    assert result.agent_hires == [
        AgentHireResult(agent_id="agent-planner", status="pending_approval", role="planner"),
        AgentHireResult(agent_id="agent-builder", status="pending_approval", role="builder"),
        AgentHireResult(agent_id="agent-qa", status="pending_approval", role="qa"),
    ]
