import httpx
import structlog

from app.models import AgentHireResult, BuildBlueprint, FactoryIntake, OrchestrationSummary

logger = structlog.stdlib.get_logger("app.paperclip")


class PaperclipOrchestrator:
    def __init__(
        self,
        base_url: str | None,
        company_id: str | None,
        agent_model: str,
        workdir: str,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.base_url = base_url
        self.company_id = company_id
        self.agent_model = agent_model
        self.workdir = workdir
        self.http_client = http_client

    def orchestrate(
        self,
        intake: FactoryIntake,
        blueprint: BuildBlueprint,
    ) -> OrchestrationSummary:
        if not self.base_url or not self.company_id:
            logger.info("paperclip_dry_run_mode")
            return OrchestrationSummary(
                dry_run=True,
                notes=[
                    "Paperclip is not configured. "
                    "Set PAPERCLIP_BASE_URL and PAPERCLIP_COMPANY_ID."
                ],
            )

        logger.info("paperclip_orchestration_started", company_id=self.company_id)
        owned_client = self.http_client is None
        client = self.http_client or httpx.Client(base_url=self.base_url.rstrip("/"), timeout=10.0)
        try:
            approval_id = self._create_approval(client, blueprint)
            agent_hires = [
                self._hire_agent(client, blueprint.product_name, agent)
                for agent in blueprint.agent_roster
            ]
            dashboard_snapshot = self._fetch_dashboard(client)
        finally:
            if owned_client:
                client.close()

        logger.info(
            "paperclip_orchestration_complete",
            approval_id=approval_id,
            agent_count=len(agent_hires),
        )
        return OrchestrationSummary(
            approval_id=approval_id,
            agent_hires=agent_hires,
            dashboard_snapshot=dashboard_snapshot,
            dry_run=False,
            notes=[
                f"{intake.github_visibility} GitHub workflow requested",
                f"{len(agent_hires)} agents requested from Paperclip",
            ],
        )

    def _create_approval(self, client: httpx.Client, blueprint: BuildBlueprint) -> str:
        response = client.post(
            f"/api/companies/{self.company_id}/approvals",
            json={
                "details": {
                    "title": f"Build request: {blueprint.product_name}",
                    "description": blueprint.summary,
                }
            },
        )
        response.raise_for_status()
        payload = response.json()
        return payload.get("approval", {}).get("id", "")

    def _hire_agent(
        self,
        client: httpx.Client,
        product_name: str,
        agent: object,
    ) -> AgentHireResult:
        role = agent.role
        response = client.post(
            f"/api/companies/{self.company_id}/agent-hires",
            json={
                "name": agent.name,
                "role": role,
                "capabilities": agent.goal,
                "desiredSkills": agent.desired_skills,
                "adapterType": "openai",
                "adapterConfig": {
                    "cwd": self.workdir,
                    "model": self.agent_model,
                    "promptTemplate": (
                        f"You are the {role} for {product_name}. "
                        f"Your primary goal is: {agent.goal}"
                    ),
                },
            },
        )
        response.raise_for_status()
        payload = response.json()
        agent_payload = payload.get("agent", {})
        return AgentHireResult(
            agent_id=agent_payload.get("id", ""),
            status=agent_payload.get("status", "unknown"),
            role=role,
        )

    def _fetch_dashboard(self, client: httpx.Client) -> dict:
        response = client.get(f"/api/companies/{self.company_id}/dashboard")
        response.raise_for_status()
        return response.json()
