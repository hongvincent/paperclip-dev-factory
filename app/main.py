from pathlib import Path

from fastapi import FastAPI, Form, Request, status
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from app.config import get_settings
from app.health import router as health_router
from app.logging_config import configure_logging
from app.middleware import RequestIdMiddleware
from app.models import FactoryIntake, FactoryRun, OnboardingPrefillRequest, OnboardingProfile
from app.onboarding import HeuristicOnboardingPrefill, OpenAIOnboardingPrefill
from app.paperclip import PaperclipOrchestrator
from app.planner import HeuristicPlanner, OpenAIPlanner
from app.repository import FactoryRepository
from app.service import DevelopmentFactoryService

APP_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))


def create_app(service: DevelopmentFactoryService | None = None) -> FastAPI:
    settings = get_settings()
    configure_logging(log_level=settings.log_level)
    settings.log_startup_info()

    app = FastAPI(title="Paperclip Dev Factory")
    app.add_middleware(RequestIdMiddleware)
    app.include_router(health_router)
    app.mount("/static", StaticFiles(directory=str(APP_DIR / "static")), name="static")
    app.state.service = service or _build_service()

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "connect-src 'self'; "
            "img-src 'self' data:; "
            "font-src 'self'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            "frame-ancestors 'none'; "
            "object-src 'none'"
        )
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        return response

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(
            request,
            "index.html",
            _template_context(
                runs=app.state.service.list_runs(),
                result=None,
                error=None,
                form_state=_build_form_state(),
            ),
        )

    @app.post("/api/requests", status_code=status.HTTP_201_CREATED)
    def create_request(intake: FactoryIntake) -> dict:
        run = app.state.service.process_intake(intake)
        return run.model_dump(mode="json")

    @app.post("/api/onboarding/prefill")
    def prefill_onboarding(request_body: OnboardingPrefillRequest) -> dict:
        suggestion = app.state.service.suggest_prefill(request_body)
        return suggestion.model_dump(mode="json")

    @app.post("/factory", response_class=HTMLResponse)
    def submit_factory_request(
        request: Request,
        idea: str = Form(...),
        target_users: str = Form(...),
        must_have_features: str = Form(...),
        constraints: str = Form(""),
        github_visibility: str = Form("public"),
        persona: str = Form(""),
        intent: str = Form(""),
        vibe: str = Form(""),
        launch_speed: str = Form(""),
    ) -> HTMLResponse:
        try:
            onboarding_profile = None
            if all([persona, intent, vibe, launch_speed]):
                onboarding_profile = OnboardingProfile(
                    persona=persona,
                    intent=intent,
                    vibe=vibe,
                    launch_speed=launch_speed,
                )
            intake = FactoryIntake(
                idea=idea,
                target_users=target_users,
                must_have_features=_split_lines(must_have_features),
                constraints=_split_lines(constraints),
                github_visibility=github_visibility,
                onboarding_profile=onboarding_profile,
            )
            run = app.state.service.process_intake(intake)
            return templates.TemplateResponse(
                request,
                "index.html",
                _template_context(
                    runs=app.state.service.list_runs(),
                    result=run,
                    error=None,
                    form_state=_form_state_from_run(run),
                ),
            )
        except ValidationError as error:
            return templates.TemplateResponse(
                request,
                "index.html",
                _template_context(
                    runs=app.state.service.list_runs(),
                    result=None,
                    error="; ".join(item["msg"] for item in error.errors()),
                    form_state=_build_form_state(
                        idea=idea,
                        target_users=target_users,
                        must_have_features=must_have_features,
                        constraints=constraints,
                        github_visibility=github_visibility,
                        persona=persona,
                        intent=intent,
                        vibe=vibe,
                        launch_speed=launch_speed,
                        initial_step=2,
                    ),
                ),
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            )

    return app


def _build_service() -> DevelopmentFactoryService:
    settings = get_settings()
    repository = FactoryRepository(settings.database_path)
    heuristic_planner = HeuristicPlanner(model_name=settings.openai_model)
    planner = (
        OpenAIPlanner(
            api_key=settings.openai_api_key,
            model_name=settings.openai_model,
            reasoning_effort=settings.openai_reasoning_effort,
        )
        if settings.openai_api_key
        else heuristic_planner
    )
    orchestrator = PaperclipOrchestrator(
        base_url=settings.paperclip_base_url,
        company_id=settings.paperclip_company_id,
        agent_model=settings.paperclip_agent_model,
        workdir=settings.paperclip_agent_workdir,
    )
    heuristic_prefill = HeuristicOnboardingPrefill(model_name=settings.openai_model)
    prefill_generator = (
        OpenAIOnboardingPrefill(
            api_key=settings.openai_api_key,
            model_name=settings.openai_model,
        )
        if settings.openai_api_key
        else heuristic_prefill
    )
    return DevelopmentFactoryService(
        repository=repository,
        planner=planner,
        orchestrator=orchestrator,
        prefill_generator=prefill_generator,
        fallback_prefill_generator=heuristic_prefill,
        fallback_planner=heuristic_planner,
    )


def _split_lines(raw_value: str) -> list[str]:
    values = [line.strip() for line in raw_value.splitlines()]
    return [value for value in values if value]

def _template_context(
    *,
    runs: list[FactoryRun],
    result: FactoryRun | None,
    error: str | None,
    form_state: dict[str, str | int],
) -> dict:
    return {
        "result": result,
        "runs": runs,
        "error": error,
        "form_state": form_state,
        "gate_items": _gate_items(result) if result else [],
        "dashboard_summary": _dashboard_summary(result) if result else None,
        "submission_feedback": _submission_feedback(result) if result else None,
    }


def _build_form_state(
    *,
    idea: str = "",
    target_users: str = "",
    must_have_features: str = "",
    constraints: str = "",
    github_visibility: str = "public",
    persona: str = "",
    intent: str = "",
    vibe: str = "",
    launch_speed: str = "",
    prefill_summary: str = "",
    initial_step: int = 0,
) -> dict[str, str | int]:
    return {
        "idea": idea,
        "target_users": target_users,
        "must_have_features": must_have_features,
        "constraints": constraints,
        "github_visibility": github_visibility,
        "persona": persona,
        "intent": intent,
        "vibe": vibe,
        "launch_speed": launch_speed,
        "prefill_summary": prefill_summary,
        "initial_step": initial_step,
    }


def _form_state_from_run(run: FactoryRun) -> dict[str, str | int]:
    profile = run.intake.onboarding_profile
    return _build_form_state(
        idea=run.intake.idea,
        target_users=run.intake.target_users,
        must_have_features="\n".join(run.intake.must_have_features),
        constraints="\n".join(run.intake.constraints),
        github_visibility=run.intake.github_visibility,
        persona=profile.persona if profile else "",
        intent=profile.intent if profile else "",
        vibe=profile.vibe if profile else "",
        launch_speed=profile.launch_speed if profile else "",
        prefill_summary=run.blueprint.summary,
        initial_step=2,
    )


def _gate_items(run: FactoryRun) -> list[dict[str, str]]:
    gate = run.verification_gate
    return [
        {"label": "입력", "status": gate.intake.status},
        {"label": "청사진", "status": gate.blueprint.status},
        {"label": "승인", "status": gate.approval.status},
        {"label": "에이전트", "status": gate.agents.status},
        {"label": "대시보드", "status": gate.dashboard.status},
    ]


def _dashboard_summary(run: FactoryRun) -> dict[str, int]:
    snapshot = run.orchestration.dashboard_snapshot or {}
    task_counts = snapshot.get("taskCounts", {})
    agent_counts = snapshot.get("agentCounts", {})
    return {
        "todo": int(task_counts.get("todo", 0)),
        "in_progress": int(task_counts.get("in_progress", 0)),
        "pending_approval": int(agent_counts.get("pending_approval", 0)),
    }


def _submission_feedback(run: FactoryRun) -> dict[str, str | list[str]]:
    orchestration = run.orchestration
    dashboard = _dashboard_summary(run)
    if orchestration.dry_run:
        summary = (
            f"'{run.blueprint.product_name}' 청사진이 준비되었습니다. "
            "결과 카드에서 청사진과 검증 게이트를 먼저 확인하세요."
        )
    else:
        summary = (
            f"'{run.blueprint.product_name}' 청사진이 준비되었습니다. "
            "결과 카드에서 방금 생성된 Approval, Agent hires, Dashboard 상태를 바로 확인하세요."
        )

    events = ["청사진과 검증 게이트가 생성되었습니다."]
    if orchestration.dry_run:
        events.append(
            "현재는 dry run 모드라 "
            "라이브 Approval과 Agent hire 요청은 보내지지 않았습니다."
        )
    elif orchestration.approval_id:
        events.append(f"Approval {orchestration.approval_id}가 생성되었습니다.")
    else:
        events.append("Approval은 아직 생성되지 않았습니다.")

    if orchestration.agent_hires:
        events.append(
            f"{len(orchestration.agent_hires)}개 에이전트 역할에 대한 "
            "요청이 접수되었습니다."
        )
    else:
        events.append("에이전트 요청 상태는 아직 비어 있습니다.")

    if orchestration.dashboard_snapshot:
        events.append(
            "Dashboard 스냅샷을 받아 "
            f"todo {dashboard['todo']}개, "
            f"pending approval {dashboard['pending_approval']}개 상태를 확인했습니다."
        )
    else:
        events.append("Dashboard 스냅샷은 아직 없습니다.")

    return {
        "title": "청사진 생성 완료",
        "summary": summary,
        "events": events,
        "next_steps": [
            "오케스트레이션 상태에서 live/dry-run 여부를 먼저 확인하세요.",
            "Approval, Agent hires, Dashboard 카드에서 방금 생성된 항목을 확인하세요.",
            "최근 요청 목록에서 저장된 청사진 이력을 다시 확인하세요.",
        ],
    }


app = create_app()
