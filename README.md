# Paperclip Dev Factory

비개발자가 요구사항만 입력하면 프로젝트 청사진을 만들고, 이를 Paperclip 오케스트레이션 계층에 연결해 에이전트 팀 구성을 시작할 수 있게 하는 MVP입니다.

## 핵심 범위

- 요구사항 접수 UI
- OpenAI 기반 청사진 생성기
- Paperclip 승인/에이전트 고용/대시보드 연동
- 검증 게이트 표시
- 로컬 검증 가능한 테스트 스위트

## 모델 선택

공식 OpenAI 문서 기준으로 기본 모델은 `gpt-5.4`입니다. 최신 모델 문서에서는 복잡한 추론과 코딩, 에이전트 워크플로에 우선적으로 `gpt-5.4`를 권장합니다. 비용/지연시간을 더 줄이고 싶으면 `gpt-5.4-mini`로 바꿀 수 있게 구성할 예정입니다.

## 환경 변수

`.env.example`을 복사해 `.env`를 만들고 값을 채우세요.

```bash
cp .env.example .env
```

필수는 아닙니다.

- `OPENAI_API_KEY`: 있으면 실모델로 청사진 생성
- `PAPERCLIP_BASE_URL`, `PAPERCLIP_COMPANY_ID`: 있으면 실 Paperclip 오케스트레이션 수행

없어도 휴리스틱 플래너와 dry-run 모드로 앱을 실행할 수 있어야 합니다.
