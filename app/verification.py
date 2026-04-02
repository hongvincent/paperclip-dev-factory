from app.models import OrchestrationSummary, StageResult, VerificationGate


def build_verification_gate(orchestration: OrchestrationSummary) -> VerificationGate:
    intake = StageResult(status="passed", details="입력 검증 완료")
    blueprint = StageResult(status="passed", details="청사진 생성 완료")

    if orchestration.dry_run:
        details = (
            orchestration.notes[0]
            if orchestration.notes
            else "Paperclip live mode not configured"
        )
        approval = StageResult(status="skipped", details=details)
        agents = StageResult(status="skipped", details=details)
        dashboard = StageResult(status="skipped", details=details)
    else:
        approval = StageResult(
            status="passed" if orchestration.approval_id else "failed",
            details="승인 생성 완료" if orchestration.approval_id else "승인 생성 실패",
        )
        agents = StageResult(
            status="passed" if orchestration.agent_hires else "failed",
            details="에이전트 고용 완료" if orchestration.agent_hires else "에이전트 고용 실패",
        )
        dashboard = StageResult(
            status="passed" if orchestration.dashboard_snapshot else "failed",
            details=(
                "대시보드 확인 완료"
                if orchestration.dashboard_snapshot
                else "대시보드 조회 실패"
            ),
        )

    return VerificationGate(
        intake=intake,
        blueprint=blueprint,
        approval=approval,
        agents=agents,
        dashboard=dashboard,
    )
