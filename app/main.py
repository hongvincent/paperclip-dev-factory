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
from app.models import FactoryIntake, OnboardingPrefillRequest, OnboardingProfile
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
            {"result": None, "runs": app.state.service.list_runs(), "error": None},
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
                {"result": run, "runs": app.state.service.list_runs(), "error": None},
            )
        except ValidationError as error:
            return templates.TemplateResponse(
                request,
                "index.html",
                {
                    "result": None,
                    "runs": app.state.service.list_runs(),
                    "error": "; ".join(item["msg"] for item in error.errors()),
                },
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


app = create_app()
