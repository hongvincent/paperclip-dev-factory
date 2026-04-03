from pathlib import Path

import pytest

from app.models import OrchestrationSummary
from app.repository import FactoryRepository
from app.service import DevelopmentFactoryService


class FakePlanner:
    def __init__(self, blueprint):
        self.blueprint = blueprint

    def generate_blueprint(self, intake):
        return self.blueprint


class FakeOrchestrator:
    def __init__(self, orchestration):
        self.orchestration = orchestration

    def orchestrate(self, intake, blueprint):
        return self.orchestration


class FakePrefillGenerator:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error

    def suggest(self, request):
        if self.error:
            raise self.error
        return self.response


def test_service_processes_intake_and_persists_run(tmp_path, sample_intake, sample_blueprint):
    repository = FactoryRepository(Path(tmp_path / "factory.db"))
    service = DevelopmentFactoryService(
        repository=repository,
        planner=FakePlanner(sample_blueprint),
        orchestrator=FakeOrchestrator(
            OrchestrationSummary(
                approval_id="app-123",
                agent_hires=[],
                dashboard_snapshot={"taskCounts": {"todo": 0}},
                dry_run=False,
                notes=[],
            )
        ),
    )

    run = service.process_intake(sample_intake)

    assert run.blueprint.product_name == "Factory Forge"
    assert service.list_runs()[0].id == run.id


def test_suggest_prefill_returns_response(
    tmp_path,
    sample_intake,
    sample_blueprint,
    sample_prefill_request,
    sample_prefill,
):
    repository = FactoryRepository(Path(tmp_path / "factory.db"))
    service = DevelopmentFactoryService(
        repository=repository,
        planner=FakePlanner(sample_blueprint),
        orchestrator=FakeOrchestrator(OrchestrationSummary(dry_run=True)),
        prefill_generator=FakePrefillGenerator(response=sample_prefill),
    )

    result = service.suggest_prefill(sample_prefill_request)

    assert result.product_name == "Ops Orbit"


def test_suggest_prefill_raises_when_no_generator(
    tmp_path,
    sample_intake,
    sample_blueprint,
    sample_prefill_request,
):
    repository = FactoryRepository(Path(tmp_path / "factory.db"))
    service = DevelopmentFactoryService(
        repository=repository,
        planner=FakePlanner(sample_blueprint),
        orchestrator=FakeOrchestrator(OrchestrationSummary(dry_run=True)),
        prefill_generator=None,
    )

    with pytest.raises(RuntimeError, match="No onboarding prefill generator configured"):
        service.suggest_prefill(sample_prefill_request)


def test_suggest_prefill_falls_back_on_primary_error(
    tmp_path,
    sample_intake,
    sample_blueprint,
    sample_prefill_request,
    sample_prefill,
):
    repository = FactoryRepository(Path(tmp_path / "factory.db"))
    failing_primary = FakePrefillGenerator(error=RuntimeError("API down"))
    fallback = FakePrefillGenerator(response=sample_prefill)
    service = DevelopmentFactoryService(
        repository=repository,
        planner=FakePlanner(sample_blueprint),
        orchestrator=FakeOrchestrator(OrchestrationSummary(dry_run=True)),
        prefill_generator=failing_primary,
        fallback_prefill_generator=fallback,
    )

    result = service.suggest_prefill(sample_prefill_request)

    assert result.product_name == "Ops Orbit"


def test_suggest_prefill_reraises_when_fallback_is_same_as_primary(
    tmp_path,
    sample_intake,
    sample_blueprint,
    sample_prefill_request,
):
    repository = FactoryRepository(Path(tmp_path / "factory.db"))
    shared_generator = FakePrefillGenerator(error=RuntimeError("broken"))
    service = DevelopmentFactoryService(
        repository=repository,
        planner=FakePlanner(sample_blueprint),
        orchestrator=FakeOrchestrator(OrchestrationSummary(dry_run=True)),
        prefill_generator=shared_generator,
        fallback_prefill_generator=shared_generator,
    )

    with pytest.raises(RuntimeError, match="broken"):
        service.suggest_prefill(sample_prefill_request)


def test_suggest_prefill_reraises_when_no_fallback(
    tmp_path,
    sample_intake,
    sample_blueprint,
    sample_prefill_request,
):
    repository = FactoryRepository(Path(tmp_path / "factory.db"))
    failing = FakePrefillGenerator(error=RuntimeError("API timeout"))
    service = DevelopmentFactoryService(
        repository=repository,
        planner=FakePlanner(sample_blueprint),
        orchestrator=FakeOrchestrator(OrchestrationSummary(dry_run=True)),
        prefill_generator=failing,
        fallback_prefill_generator=None,
    )

    with pytest.raises(RuntimeError, match="API timeout"):
        service.suggest_prefill(sample_prefill_request)
