# 📎 Paperclip Dev Factory

> 비개발자가 요구사항만 입력하면 프로젝트 청사진을 만들고, Paperclip 오케스트레이션 계층에 연결해 에이전트 팀 구성을 시작할 수 있게 하는 프로덕션 급 MVP

[![Tests](https://img.shields.io/badge/tests-50_passing-brightgreen)]() [![Coverage](https://img.shields.io/badge/coverage-99%25-brightgreen)]() [![E2E](https://img.shields.io/badge/e2e-browser_verified-brightgreen)]()

---

## 🏗️ 아키텍처

```
┌─────────────┐
│   Browser   │  3-step onboarding wizard
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────────┐
│            FastAPI Server                    │
│  ┌──────────────────────────────────────┐   │
│  │  RequestIdMiddleware (UUID tracking) │   │
│  │  SecurityHeaders (CSP, X-Frame, etc) │   │
│  │  StructLog (request correlation)     │   │
│  └──────────────────────────────────────┘   │
│                                              │
│  Routes: /, /factory, /api/*, /health       │
└────┬──────────────────┬─────────────────────┘
     │                  │
     ▼                  ▼
┌─────────────┐   ┌──────────────────────┐
│  SQLite DB  │   │  OpenAI gpt-5.4      │
│  (WAL mode) │   │  (reasoning effort)  │
└─────────────┘   └──────────┬───────────┘
     │                       │
     │                       ▼
     │             ┌─────────────────────┐
     │             │  Blueprint JSON     │
     │             │  (planner/builder/  │
     └────────────>│   qa agent roster)  │
                   └──────────┬──────────┘
                              │
                              ▼
                   ┌──────────────────────┐
                   │ Paperclip Orchestrator│
                   │ - Approval API       │
                   │ - Agent Hire API     │
                   │ - Dashboard API      │
                   └──────────────────────┘
                              │
                              ▼
                   ┌──────────────────────┐
                   │  Verification Gate    │
                   │  (5-stage checks)    │
                   └──────────────────────┘
```

## ✨ 핵심 기능

- **🎯 3단계 온보딩 위저드**
  - Step 1: 아이디어 브리프 (한 줄이면 충분)
  - Step 2: 역할/의도/톤/속도 선택 (카드 칩 UI)
  - Step 3: AI 초안 확인 + 수정 -> 청사진 생성

- **🤖 AI 청사진 생성**
  - OpenAI gpt-5.4 (reasoning effort: medium)
  - 폴백: 휴리스틱 플래너 (API 키 없어도 동작)
  - 자동 에이전트 구성 (planner/builder/qa)

- **🔗 Paperclip 오케스트레이션**
  - 별도 `paperclip-orchestration` 서버와 연동
  - 승인 생성, 에이전트 고용, 대시보드 조회
  - 미설정 시 Dry-run 모드로 안전하게 폴백

- **✅ 5단계 검증 게이트**
  - Intake → Blueprint → Approval → Agents → Dashboard
  - 각 단계별 passed/failed/skipped 표시

- **📊 프로덕션 품질**
  - 구조화된 로깅 (structlog + request ID)
  - Health/Readiness 체크
  - SQLite WAL 모드 (동시 접근 안전)
  - 에러 폴백 (planner/orchestrator)
  - Docker + docker-compose
  - CI/CD (GitHub Actions)

## 🚀 다른 피시에서 바로 쓰기

이 프로젝트는 이제 **두 저장소를 같이 실행**하는 구성이 가장 자연스럽습니다.

- UI/온보딩 클라이언트: `paperclip-dev-factory`
- 오케스트레이션 서버: `paperclip-orchestration`

### 1) 저장소 클론

```bash
git clone https://github.com/hongvincent/paperclip-dev-factory.git
git clone https://github.com/hongvincent/paperclip-orchestration.git
```

### 1.5) 가장 쉬운 실행: 통합 Docker Compose

두 저장소를 **같은 상위 디렉터리**에 클론했다면 `paperclip-dev-factory` 안의
`docker-compose.stack.yml` 하나로 같이 띄울 수 있습니다.

```bash
cd paperclip-dev-factory
cp .env.example .env
docker compose -f docker-compose.stack.yml up --build
```

이 방법은 아래를 한 번에 처리합니다.

- `paperclip-orchestration` 빌드/실행
- `paperclip-dev-factory` 빌드/실행
- Dev Factory가 `http://orchestration:3100` 으로 자동 연결

브라우저 접속:

- UI: `http://localhost:8000`
- orchestration health: `http://localhost:3100/health`

OpenAI를 같이 쓰고 싶다면 `.env` 안의 `OPENAI_API_KEY`만 채우면 됩니다.

### 2) 오케스트레이션 서버 실행

터미널 A:

```bash
cd paperclip-orchestration
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e ".[dev]"
make run
```

정상 실행되면 `http://localhost:3100/health` 가 응답합니다.

### 3) Dev Factory 실행

터미널 B:

```bash
cd paperclip-dev-factory
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e ".[dev]"
```

`.env`에서 최소한 아래 값을 맞춰주세요.

```bash
PAPERCLIP_BASE_URL=http://localhost:3100
PAPERCLIP_COMPANY_ID=test-company-123
PAPERCLIP_AGENT_WORKDIR=/absolute/path/to/paperclip-dev-factory
OPENAI_API_KEY=
```

- `OPENAI_API_KEY`는 비워도 됩니다. 비워두면 AI 프리필과 청사진 생성은 휴리스틱 폴백으로 동작합니다.
- 실제 OpenAI 응답을 쓰고 싶다면 `OPENAI_API_KEY`만 채우면 됩니다.

그다음 실행:

```bash
make run
```

브라우저에서 `http://localhost:8000` 접속 후 온보딩을 완료하면,

- Approval 생성
- Agent 3개 hire 요청
- Dashboard 조회

까지 실제 local orchestration 서버에 반영됩니다.

### 4) 가장 빠른 검증 순서

```bash
curl http://localhost:3100/health
curl http://localhost:8000/health
```

그 다음 브라우저에서:

1. 아이디어 브리프 입력
2. Routing 선택
3. `AI 초안 만들기`
4. `청사진 만들기`

결과 카드에서 아래가 보이면 live 연동 성공입니다.

- `라이브 Paperclip 연결됨`
- approval id
- `planner / builder / qa · pending_approval`
- dashboard 요약
- 검증 게이트 5개 `passed`

## 🚀 빠른 시작

### 방법 1: Docker (추천)

```bash
# 1. .env 설정
cp .env.example .env
# OPENAI_API_KEY= 에 키 입력 (선택사항)

# 2. 실행
docker compose up --build

# -> http://localhost:8000 접속
```

### 방법 2: 로컬 개발

```bash
# 1. Python 의존성
make install

# 2. .env 설정
cp .env.example .env
# 3. 필요 시 orchestration 연결 값 입력
# PAPERCLIP_BASE_URL=http://localhost:3100
# PAPERCLIP_COMPANY_ID=test-company-123

# 4. 실행
# 3. 실행
make run

# -> http://localhost:8000 접속
```

## 📖 사용 가이드

### 온보딩 플로우

```
┌─────────────────────────────────────────────────────────────┐
│  Step 1: Intent                                             │
│  ─────────────────────────────────────────────────────────  │
│  무엇을 만들고 싶은지만 말해 주세요                        │
│                                                             │
│  [텍스트 영역: 아이디어 브리프]                            │
│                                                             │
│  예: "운영팀의 반복 요청을 자동 분류하고,                  │
│       승인과 작업 생성을 한 화면에서 처리하는 서비스"      │
│                                                             │
│                                           [ 다음 단계 ] → │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  Step 2: Routing                                            │
│  ─────────────────────────────────────────────────────────  │
│  첫 실행 경험을 라우팅할게요                                │
│                                                             │
│  당신은 누구인가요?                                         │
│  [1인 창업자] [운영 매니저] [크리에이터] [에이전시] ...    │
│                                                             │
│  주된 목적은 무엇인가요?                                    │
│  [신규 제품 출시] [워크플로 자동화] [내부 툴] ...          │
│                                                             │
│  원하는 톤은?                                               │
│  [Premium] [Bold] [Minimal] [Playful]                       │
│                                                             │
│  어느 속도로?                                               │
│  [이번 주 데모] [이번 달 출시] [가설 검증 우선]            │
│                                                             │
│                    [ AI 초안 만들기 ] → (GPT-5.4 호출)    │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  Step 3: AI Draft                                           │
│  ─────────────────────────────────────────────────────────  │
│  AI 초안을 다듬고 바로 청사진으로 전환하세요                │
│                                                             │
│  ✅ 초안이 생성되었습니다                                   │
│                                                             │
│  [대상 사용자 - AI가 채움]                                  │
│  [핵심 기능 - AI가 채움]                                    │
│  [제약 조건 - AI가 채움]                                    │
│  [GitHub 공개 범위]                                         │
│                                                             │
│  (언제든 수정 가능)                                         │
│                                                             │
│                               [ 청사진 만들기 ] → (제출)   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  결과                                                        │
│  ─────────────────────────────────────────────────────────  │
│  ✨ 청사진이 생성되었습니다!                                │
│                                                             │
│  📦 Product: "운영 요청 자동 분류 및 승인 워크플로우"      │
│                                                             │
│  👥 에이전트 구성:                                          │
│     • planner: 운영 요청 처리 흐름과 화면 구성 정의        │
│     • builder: 요청 분류·승인·작업 생성 기능 구현          │
│     • qa: 분류 정확도와 흐름 안정성 검증                   │
│                                                             │
│  ✅ 검증 게이트:                                            │
│     ✓ 입력 검증 완료                                        │
│     ✓ 청사진 생성 완료                                      │
│     ✓ 승인 생성 완료 또는 dry-run 표시                      │
│     ✓ 에이전트 고용 완료 또는 dry-run 표시                  │
│     ✓ 대시보드 조회 완료 또는 dry-run 표시                  │
└─────────────────────────────────────────────────────────────┘
```

### 결과 카드 읽는 법

- **오케스트레이션 상태**: live 연결인지 dry-run인지 바로 표시
- **Approval**: 생성된 승인 id
- **Agent hires**: planner / builder / qa 상태
- **Dashboard**: todo / in progress / pending approval 요약
- **검증 게이트**: Intake → Blueprint → Approval → Agents → Dashboard 상태

### 다른 피시에서 쓸 때 자주 헷갈리는 점

- `paperclip-dev-factory`만 실행하면 기본적으로는 dry-run이어도 동작합니다.
- live 흐름을 보려면 `paperclip-orchestration`을 먼저 켜야 합니다.
- `PAPERCLIP_AGENT_WORKDIR`는 Dev Factory 저장소 절대경로로 넣는 편이 가장 안전합니다.
- OpenAI 키가 없어도 데모는 가능합니다.
- Docker로 두 개를 같이 띄우려면 `paperclip-dev-factory/docker-compose.stack.yml` 을 쓰면 됩니다.

## 🧪 테스트

### Python Unit + Integration (50 tests, 99% coverage)

```bash
make test      # 전체 실행
make coverage  # 커버리지 리포트
```

**커버리지 상세:**
```
app/config.py          100%
app/main.py            100%
app/models.py          100%
app/service.py         100%
app/planner.py         100%
app/onboarding.py      100%
app/paperclip.py        98%
app/repository.py      100%
app/health.py           91%
app/logging_config.py  100%
app/middleware.py      100%
app/text_utils.py      100%
app/verification.py    100%
─────────────────────────
TOTAL                   99%
```

### E2E Tests (34 tests, Playwright)

```bash
cd e2e && npx playwright test
```

**테스트 시나리오:**
1. ✅ Page load + security headers
2. ✅ Progress rail (3 steps)
3. ✅ Step navigation (next/prev)
4. ✅ Live preview updates
5. ✅ Chip selection + routing
6. ✅ AI prefill integration
7. ✅ Full journey (idea → draft → blueprint)
8. ✅ API endpoints (/api/requests, /api/onboarding/prefill)
9. ✅ Health checks (/health, /health/ready)
10. ✅ Error handling (422 validation)
11. ✅ Mobile responsive

**생성된 아티팩트:**
- `e2e/artifacts/full-journey-result.png` - 전체 여정 완료 화면
- `e2e/artifacts/mobile-viewport.png` - 모바일 뷰포트
- `playwright-report/index.html` - 인터랙티브 리포트