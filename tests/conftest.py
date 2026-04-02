from datetime import UTC, datetime

import pytest

from app.models import (
    AgentBlueprint,
    AgentHireResult,
    BuildBlueprint,
    FactoryIntake,
    FactoryRun,
    OnboardingPrefillRequest,
    OnboardingPrefillResponse,
    OrchestrationSummary,
    StageResult,
    VerificationGate,
)


@pytest.fixture
def sample_intake() -> FactoryIntake:
    return FactoryIntake(
        idea=(
            "비개발자가 서비스 아이디어를 설명하면 "
            "에이전트 팀이 계획을 세우고 개발 준비를 진행하는 공장형 플랫폼"
        ),
        target_users="창업자와 운영자",
        must_have_features=[
            "요구사항 입력 폼",
            "청사진 자동 생성",
            "Paperclip 승인 생성",
            "에이전트 역할 배정",
        ],
        constraints=["MVP 범위 유지", "검증 게이트 제공"],
        github_visibility="public",
    )


@pytest.fixture
def sample_blueprint(sample_intake: FactoryIntake) -> BuildBlueprint:
    return BuildBlueprint(
        product_name="Factory Forge",
        summary="비개발자 아이디어를 Paperclip 기반 개발 오케스트레이션으로 전환합니다.",
        target_users=sample_intake.target_users,
        mvp_scope=sample_intake.must_have_features,
        agent_roster=[
            AgentBlueprint(
                name="Blueprint Planner",
                role="planner",
                goal="청사진과 승인 요청 생성",
            ),
            AgentBlueprint(name="Build Captain", role="builder", goal="실행 에이전트 구성"),
            AgentBlueprint(name="QA Sentinel", role="qa", goal="검증 게이트 확인"),
        ],
        verification_checks=[
            "요구사항 검증",
            "청사진 생성",
            "승인 요청 생성",
            "에이전트 고용 요청",
            "대시보드 조회",
        ],
        chosen_model="gpt-5.4",
    )


@pytest.fixture
def sample_gate() -> VerificationGate:
    return VerificationGate(
        intake=StageResult(status="passed", details="입력 검증 완료"),
        blueprint=StageResult(status="passed", details="청사진 생성 완료"),
        approval=StageResult(status="passed", details="승인 생성 완료"),
        agents=StageResult(status="passed", details="에이전트 고용 완료"),
        dashboard=StageResult(status="passed", details="대시보드 확인 완료"),
    )


@pytest.fixture
def sample_run(
    sample_intake: FactoryIntake,
    sample_blueprint: BuildBlueprint,
    sample_gate: VerificationGate,
) -> FactoryRun:
    return FactoryRun(
        id="run-123",
        created_at=datetime(2026, 4, 1, tzinfo=UTC),
        intake=sample_intake,
        blueprint=sample_blueprint,
        orchestration=OrchestrationSummary(
            approval_id="app-123",
            agent_hires=[
                AgentHireResult(agent_id="agent-1", status="pending_approval", role="planner"),
                AgentHireResult(agent_id="agent-2", status="pending_approval", role="builder"),
                AgentHireResult(agent_id="agent-3", status="pending_approval", role="qa"),
            ],
            dashboard_snapshot={"taskCounts": {"todo": 3}},
            dry_run=False,
            notes=[],
        ),
        verification_gate=sample_gate,
    )


@pytest.fixture
def sample_prefill_request() -> OnboardingPrefillRequest:
    return OnboardingPrefillRequest(
        idea=(
            "운영팀이 반복 문의와 작업 요청을 자동화할 수 있는 "
            "AI 기반 워크스페이스를 만들고 싶어요."
        ),
        persona="ops-manager",
        intent="automate-workflow",
        vibe="premium",
        launch_speed="this-month",
    )


@pytest.fixture
def sample_prefill() -> OnboardingPrefillResponse:
    return OnboardingPrefillResponse(
        product_name="Ops Orbit",
        hero_summary="반복 운영 요청을 카드형 AI 워크플로로 자동화하는 프리미엄 운영 허브",
        target_users="반복 작업과 승인 플로우를 줄이고 싶은 운영팀과 팀 리드",
        must_have_features=[
            "AI 요청 분류",
            "자동 작업 생성",
            "승인 큐",
            "진행 상태 대시보드",
        ],
        constraints=[
            "초기 MVP는 핵심 운영 시나리오에 집중",
            "민감 정보는 사용자가 검토 후 확정",
        ],
    )
