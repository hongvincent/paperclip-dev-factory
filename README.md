# 📎 Paperclip Dev Factory

> 비개발자가 요구사항만 입력하면 프로젝트 청사진을 만들고, Paperclip 오케스트레이션 계층에 연결해 에이전트 팀 구성을 시작할 수 있게 하는 프로덕션 급 MVP

[![Tests](https://img.shields.io/badge/tests-47_passing-brightgreen)]() [![Coverage](https://img.shields.io/badge/coverage-99%25-brightgreen)]() [![E2E](https://img.shields.io/badge/e2e-34_passing-brightgreen)]()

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
  - 승인 생성, 에이전트 고용, 대시보드 조회
  - Dry-run 모드 (Paperclip 미설정 시)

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
│     ⊘ 승인 생성 (Paperclip 미설정 시 skipped)             │
│     ⊘ 에이전트 고용 (dry-run)                              │
│     ⊘ 대시보드 조회 (dry-run)                              │
└─────────────────────────────────────────────────────────────┘
```

## 🧪 테스트

### Python Unit + Integration (47 tests, 99% coverage)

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