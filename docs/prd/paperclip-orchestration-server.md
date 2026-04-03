# Paperclip Orchestration Server - PRD

## Executive Summary

Build the backend orchestration server that receives blueprints from paperclip-dev-factory, manages approval workflows, hires AI agents, coordinates task execution, and provides real-time dashboard state.

**Client:** paperclip-dev-factory (already built, sends blueprints via HTTP)
**Server:** paperclip-orchestration (to be built)
**Port:** 3100 (configurable)

---

## Client Integration Contract

The client at `/Users/sungminnetworks/SIDE/paperclip-dev-factory` makes these exact API calls:

### 1. Create Approval

```http
POST /api/companies/{company_id}/approvals
Content-Type: application/json

{
  "details": {
    "title": "Build request: {product_name}",
    "description": "{summary}"
  }
}
```

**Expected Response:**
```json
{
  "approval": {
    "id": "approval-uuid",
    "status": "pending",
    "title": "Build request: Product Name",
    "description": "Product summary",
    "created_at": "2026-04-03T13:00:00Z"
  }
}
```

### 2. Hire Agent

```http
POST /api/companies/{company_id}/agent-hires
Content-Type: application/json

{
  "name": "Blueprint Planner",
  "role": "planner",
  "capabilities": "청사진 설계와 승인 요청 생성",
  "desiredSkills": ["planning", "requirements"],
  "adapterType": "openai",
  "adapterConfig": {
    "cwd": "/path/to/project",
    "model": "gpt-5.4-mini",
    "promptTemplate": "You are the planner for Product. Your goal is: {goal}"
  }
}
```

**Expected Response:**
```json
{
  "agent": {
    "id": "agent-uuid",
    "name": "Blueprint Planner",
    "role": "planner",
    "status": "pending_approval",
    "capabilities": "청사진 설계와 승인 요청 생성",
    "created_at": "2026-04-03T13:00:00Z"
  }
}
```

### 3. Fetch Dashboard

```http
GET /api/companies/{company_id}/dashboard
```

**Expected Response:**
```json
{
  "taskCounts": {
    "todo": 5,
    "in_progress": 2,
    "completed": 10
  },
  "agentCounts": {
    "idle": 1,
    "working": 2,
    "pending_approval": 3
  }
}
```

---

## Prompt for Next Agent

```
Build the Paperclip Orchestration Server (Phase 1) that integrates with paperclip-dev-factory.

CONTEXT:
- Client (paperclip-dev-factory) is ALREADY BUILT at /Users/sungminnetworks/SIDE/paperclip-dev-factory
- Client expects server at http://localhost:3100
- Client sends blueprints and expects specific JSON responses

READ THIS PRD:
/Users/sungminnetworks/SIDE/paperclip-dev-factory/docs/prd/paperclip-orchestration-server.md

REQUIREMENTS:
1. Create new project: /Users/sungminnetworks/SIDE/paperclip-orchestration
2. Implement 3 exact API endpoints:
   - POST /api/companies/{company_id}/approvals
   - POST /api/companies/{company_id}/agent-hires
   - GET /api/companies/{company_id}/dashboard
3. FastAPI + SQLite (WAL mode) + structlog
4. Return EXACT JSON schemas the client expects
5. 95%+ test coverage
6. Docker + docker-compose (port 3100)
7. Health checks (/health, /health/ready)

CRITICAL:
- Client code is IMMUTABLE - do not modify paperclip-dev-factory
- Response schemas must match EXACTLY (see section "Client Integration Contract")
- Test integration by running both servers together

VERIFICATION:
Run paperclip-dev-factory with PAPERCLIP_BASE_URL=http://localhost:3100 and PAPERCLIP_COMPANY_ID=test-company-123
Submit a blueprint through the UI
Verify all 5 verification gate stages show ✅ passed

DELIVERABLE:
Working server where paperclip-dev-factory's verification gate shows all 5 stages passed (no "Paperclip is not configured" messages).
```
