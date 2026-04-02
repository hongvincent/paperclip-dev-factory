from datetime import UTC, datetime
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field


class OnboardingProfile(BaseModel):
    persona: Literal["solo-founder", "ops-manager", "creator", "agency", "team-lead"]
    intent: Literal["launch-product", "automate-workflow", "internal-tool", "client-delivery"]
    vibe: Literal["premium", "bold", "minimal", "playful"]
    launch_speed: Literal["this-week", "this-month", "research-first"]


class FactoryIntake(BaseModel):
    idea: str = Field(min_length=12, max_length=5000)
    target_users: str = Field(min_length=3, max_length=300)
    must_have_features: list[str] = Field(min_length=1, max_length=10)
    constraints: list[str] = Field(default_factory=list, max_length=10)
    github_visibility: Literal["public", "private"] = "public"
    onboarding_profile: OnboardingProfile | None = None


class OnboardingPrefillRequest(BaseModel):
    idea: str = Field(min_length=12, max_length=2000)
    persona: Literal["solo-founder", "ops-manager", "creator", "agency", "team-lead"]
    intent: Literal["launch-product", "automate-workflow", "internal-tool", "client-delivery"]
    vibe: Literal["premium", "bold", "minimal", "playful"]
    launch_speed: Literal["this-week", "this-month", "research-first"]


class OnboardingPrefillResponse(BaseModel):
    product_name: str
    hero_summary: str
    target_users: str
    must_have_features: list[str] = Field(min_length=3)
    constraints: list[str] = Field(min_length=2)


class AgentBlueprint(BaseModel):
    name: str
    role: str
    goal: str
    desired_skills: list[str] = Field(default_factory=list)


class BuildBlueprint(BaseModel):
    product_name: str
    summary: str
    target_users: str
    mvp_scope: list[str] = Field(min_length=1)
    agent_roster: list[AgentBlueprint] = Field(min_length=1)
    verification_checks: list[str] = Field(min_length=1)
    chosen_model: str


class AgentHireResult(BaseModel):
    agent_id: str
    status: str
    role: str


class OrchestrationSummary(BaseModel):
    approval_id: str | None = None
    agent_hires: list[AgentHireResult] = Field(default_factory=list)
    dashboard_snapshot: dict = Field(default_factory=dict)
    dry_run: bool = False
    notes: list[str] = Field(default_factory=list)


class StageResult(BaseModel):
    status: Literal["passed", "failed", "skipped", "pending"]
    details: str


class VerificationGate(BaseModel):
    intake: StageResult
    blueprint: StageResult
    approval: StageResult
    agents: StageResult
    dashboard: StageResult

    @property
    def is_live_ready(self) -> bool:
        return all(
            stage.status == "passed"
            for stage in (
                self.intake,
                self.blueprint,
                self.approval,
                self.agents,
                self.dashboard,
            )
        )


class FactoryRun(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    intake: FactoryIntake
    blueprint: BuildBlueprint
    orchestration: OrchestrationSummary
    verification_gate: VerificationGate
