from pathlib import Path

import pytest

from app.models import OrchestrationSummary
from app.repository import FactoryRepository
from app.service import DevelopmentFactoryService


class ErrorPlanner:
    def __init__(self, error_cls=RuntimeError):
        self.error_cls = error_cls

    def generate_blueprint(self, intake):
        raise self.error_cls("OpenAI API timeout")


class FakePlanner:
    def __init__(self, blueprint):
        self.blueprint = blueprint

    def generate_blueprint(self, intake):
        return self.blueprint


class FakeOrchestrator:
    def __init__(self, orchestration=None, error=None):
        self.orchestration = orchestration
        self.error = error

    def orchestrate(self, intake, blueprint):
        if self.error:
            raise self.error
        return self.orchestration


def test_process_intake_falls_back_to_heuristic_on_openai_error(
    tmp_path,
    sample_intake,
    sample_blueprint,
):
    repository = FactoryRepository(Path(tmp_path / "factory.db"))
    service = DevelopmentFactoryService(
        repository=repository,
        planner=ErrorPlanner(),
        orchestrator=FakeOrchestrator(
            orchestration=OrchestrationSummary(dry_run=True)
        ),
        fallback_planner=FakePlanner(sample_blueprint),
    )

    run = service.process_intake(sample_intake)

    assert run.blueprint.product_name == "Factory Forge"


def test_process_intake_logs_and_reraises_when_no_fallback_planner(
    tmp_path,
    sample_intake,
):
    repository = FactoryRepository(Path(tmp_path / "factory.db"))
    service = DevelopmentFactoryService(
        repository=repository,
        planner=ErrorPlanner(),
        orchestrator=FakeOrchestrator(
            orchestration=OrchestrationSummary(dry_run=True)
        ),
    )

    with pytest.raises(RuntimeError, match="OpenAI API timeout"):
        service.process_intake(sample_intake)


def test_process_intake_handles_orchestrator_error_gracefully(
    tmp_path,
    sample_intake,
    sample_blueprint,
):
    repository = FactoryRepository(Path(tmp_path / "factory.db"))
    service = DevelopmentFactoryService(
        repository=repository,
        planner=FakePlanner(sample_blueprint),
        orchestrator=FakeOrchestrator(error=ConnectionError("Paperclip unreachable")),
    )

    run = service.process_intake(sample_intake)

    assert run.orchestration.dry_run is True
    assert "unreachable" in run.orchestration.notes[0].lower()
