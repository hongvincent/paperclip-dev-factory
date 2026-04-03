import structlog

from app.models import (
    FactoryIntake,
    FactoryRun,
    OnboardingPrefillRequest,
    OnboardingPrefillResponse,
    OrchestrationSummary,
)
from app.onboarding import PrefillGenerator
from app.paperclip import PaperclipOrchestrator
from app.planner import Planner
from app.repository import FactoryRepository
from app.verification import build_verification_gate

logger = structlog.stdlib.get_logger("app.service")


class DevelopmentFactoryService:
    def __init__(
        self,
        repository: FactoryRepository,
        planner: Planner,
        orchestrator: PaperclipOrchestrator,
        prefill_generator: PrefillGenerator | None = None,
        fallback_prefill_generator: PrefillGenerator | None = None,
        fallback_planner: Planner | None = None,
    ) -> None:
        self.repository = repository
        self.planner = planner
        self.orchestrator = orchestrator
        self.prefill_generator = prefill_generator
        self.fallback_prefill_generator = fallback_prefill_generator
        self.fallback_planner = fallback_planner

    def process_intake(self, intake: FactoryIntake) -> FactoryRun:
        blueprint = self._generate_blueprint(intake)
        orchestration = self._orchestrate(intake, blueprint)
        run = FactoryRun(
            intake=intake,
            blueprint=blueprint,
            orchestration=orchestration,
            verification_gate=build_verification_gate(orchestration),
        )
        return self.repository.create(run)

    def list_runs(self) -> list[FactoryRun]:
        return self.repository.list_runs()

    def suggest_prefill(self, request: OnboardingPrefillRequest) -> OnboardingPrefillResponse:
        if self.prefill_generator is None:
            raise RuntimeError("No onboarding prefill generator configured")

        try:
            return self.prefill_generator.suggest(request)
        except Exception:
            if (
                self.fallback_prefill_generator is not None
                and self.fallback_prefill_generator is not self.prefill_generator
            ):
                return self.fallback_prefill_generator.suggest(request)
            raise

    def _generate_blueprint(self, intake: FactoryIntake):
        try:
            return self.planner.generate_blueprint(intake)
        except Exception as exc:
            if self.fallback_planner is not None:
                logger.warning(
                    "planner_failed_using_fallback",
                    error=str(exc),
                )
                return self.fallback_planner.generate_blueprint(intake)
            logger.error("planner_failed_no_fallback", error=str(exc))
            raise

    def _orchestrate(self, intake: FactoryIntake, blueprint):
        try:
            return self.orchestrator.orchestrate(intake, blueprint)
        except Exception as exc:
            logger.warning(
                "orchestrator_failed_returning_dry_run",
                error=str(exc),
            )
            return OrchestrationSummary(
                dry_run=True,
                notes=[f"Orchestration failed: {exc}"],
            )
