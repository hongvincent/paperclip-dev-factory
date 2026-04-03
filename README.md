# Paperclip Dev Factory

비개발자가 요구사항만 입력하면 프로젝트 청사진을 만들고, Paperclip 오케스트레이션 계층에 연결해 에이전트 팀 구성을 시작할 수 있게 하는 MVP입니다.

## 아키텍처

```
User (Browser)
  |
  |  3-step onboarding wizard
  v
FastAPI  ──>  OpenAI (gpt-5.4)  ──>  Blueprint JSON
  |                                       |
  |  (fallback: HeuristicPlanner)         v
  |                               Paperclip Orchestrator
  v                                  (approval + agent hire)
SQLite (WAL mode)                         |
  |                                       v
  v                                  Dashboard snapshot
VerificationGate
  (intake / blueprint / approval / agents / dashboard)
```

## 핵심 범위

- 3단계 온보딩 위저드 (Intent -> Routing -> AI Draft)
- OpenAI gpt-5.4 기반 청사진 생성 (키 없이도 휴리스틱 모드 동작)
- Paperclip 승인/에이전트 고용/대시보드 연동 (미설정 시 dry-run)
- 검증 게이트 표시 (5단계: intake/blueprint/approval/agents/dashboard)
- 구조화된 로깅 + 요청 ID 추적
- Health/Readiness 엔드포인트

## 빠른 시작

### 1. 로컬 실행

```bash
# 의존성 설치
make install

# .env 설정 (선택 - 없어도 휴리스틱 모드로 동작)
cp .env.example .env
# OPENAI_API_KEY= 에 키를 넣으면 실 AI 청사진 생성

# 서버 실행
make run
# -> http://localhost:8000 접속
```

### 2. Docker 실행

```bash
# .env 설정
cp .env.example .env

# 빌드 + 실행
docker compose up --build
# -> http://localhost:8000 접속
```

## 사용 흐름

1. **Step 1 - Intent**: 아이디어 브리프 입력 (한 줄이면 충분)
2. **Step 2 - Routing**: 역할/의도/톤/속도 선택 -> "AI 초안 만들기" 클릭
3. **Step 3 - AI Draft**: AI가 채워준 대상 사용자/기능/제약 조건을 확인/수정 -> "청사진 만들기"
4. **결과**: 에이전트 구성 (planner/builder/qa)과 검증 게이트 확인

## API 엔드포인트

| Method | Path | 설명 |
|--------|------|------|
| `GET` | `/` | 온보딩 위저드 UI |
| `POST` | `/factory` | 폼 제출 -> 청사진 생성 (HTML) |
| `POST` | `/api/requests` | JSON API -> FactoryRun 반환 |
| `POST` | `/api/onboarding/prefill` | AI 온보딩 초안 생성 |
| `GET` | `/health` | 헬스 체크 |
| `GET` | `/health/ready` | 레디니스 (DB 연결 확인) |

## 환경 변수

| 변수 | 기본값 | 설명 |
|------|--------|------|
| `ENVIRONMENT` | `development` | 환경 구분 |
| `LOG_LEVEL` | `INFO` | 로그 레벨 |
| `OPENAI_API_KEY` | (없음) | 있으면 실모델, 없으면 휴리스틱 |
| `OPENAI_MODEL` | `gpt-5.4` | OpenAI 모델명 |
| `OPENAI_REASONING_EFFORT` | `medium` | 추론 수준 (low/medium/high) |
| `PAPERCLIP_BASE_URL` | (없음) | Paperclip API 주소 |
| `PAPERCLIP_COMPANY_ID` | (없음) | Paperclip 회사 ID |
| `DATABASE_PATH` | `./data/factory.db` | SQLite DB 경로 |

## 개발

```bash
# 의존성 설치
make install

# 테스트 실행
make test

# 커버리지 확인 (95% 이상 필수)
make coverage

# 린트
make lint
make lint-fix
```

### 프로젝트 구조

```
app/
  config.py          # pydantic-settings 기반 설정
  main.py            # FastAPI 앱, 라우트, 미들웨어 연결
  models.py          # Pydantic 모델 (Intake, Blueprint, Run 등)
  planner.py         # HeuristicPlanner + OpenAIPlanner
  onboarding.py      # 온보딩 프리필 생성 (휴리스틱 + OpenAI)
  paperclip.py       # Paperclip API 연동 (승인/고용/대시보드)
  service.py         # 비즈니스 로직 + 폴백/에러 처리
  verification.py    # 검증 게이트 빌더
  repository.py      # SQLite 저장소 (WAL 모드)
  text_utils.py      # 공유 유틸 (이름 생성, 텍스트 축약, JSON 파싱)
  health.py          # /health, /health/ready 엔드포인트
  logging_config.py  # structlog 구성
  middleware.py       # Request ID 미들웨어
  templates/          # Jinja2 HTML 템플릿
  static/             # CSS, JS, favicon
tests/               # 47개 테스트, 99%+ 커버리지
Dockerfile           # 프로덕션 컨테이너 이미지
docker-compose.yml   # 로컬 Docker 실행
Makefile             # 개발 워크플로 자동화
.github/workflows/   # CI 파이프라인 (lint + test)
```

## 기술 스택

- **Backend**: Python 3.11+, FastAPI, Pydantic v2
- **AI**: OpenAI Responses API (gpt-5.4)
- **Storage**: SQLite (WAL mode)
- **Logging**: structlog (구조화된 로깅 + 요청 ID 추적)
- **Resilience**: 플래너/오케스트레이터 폴백, 서비스 레이어 에러 처리
- **Testing**: pytest, 47 tests, 99%+ coverage
- **CI/CD**: GitHub Actions, ruff, coverage gate (95%)
- **Deploy**: Docker, docker-compose
