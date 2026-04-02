from pathlib import Path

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
