from app.models import AgentHireResult, OrchestrationSummary
from app.verification import build_verification_gate


def test_verification_gate_passes_for_live_successful_orchestration():
    orchestration = OrchestrationSummary(
        approval_id="app-123",
        agent_hires=[
            AgentHireResult(agent_id="agent-1", status="pending_approval", role="planner"),
            AgentHireResult(agent_id="agent-2", status="pending_approval", role="builder"),
        ],
        dashboard_snapshot={"taskCounts": {"todo": 2}},
        dry_run=False,
        notes=[],
    )

    gate = build_verification_gate(orchestration)

    assert gate.is_live_ready is True
    assert gate.approval.status == "passed"
    assert gate.agents.status == "passed"


def test_verification_gate_skips_live_steps_for_dry_run():
    orchestration = OrchestrationSummary(
        approval_id=None,
        agent_hires=[],
        dashboard_snapshot={},
        dry_run=True,
        notes=["Paperclip is not configured"],
    )

    gate = build_verification_gate(orchestration)

    assert gate.is_live_ready is False
    assert gate.approval.status == "skipped"
    assert gate.dashboard.status == "skipped"
