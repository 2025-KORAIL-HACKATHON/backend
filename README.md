# 코레일톡 여행상품·패스 개선 백엔드 (FastAPI + PostgreSQL + Prisma)

코레일톡 여행상품·패스 개선 모바일 웹앱(Next.js 프론트엔드)과 연동되는 REST API 및 실시간 1:1 WebSocket 채팅 API 서버입니다.

## 기술 스택
- **Framework**: FastAPI (Python 3.11+)
- **Database & ORM**: PostgreSQL 16 + Prisma (`prisma-client-py`)
- **Auth**: JWT (`Authorization: Bearer <token>`) + 개발/테스트용 더미 로그인(`/api/v1/auth/dev-login`) 및 `X-Test-User-Id` 헤더 지원
- **Realtime**: FastAPI WebSocket (`/api/v1/chat/ws/{roomId}`)
- **Docs**: OpenAPI 3.1 / Swagger UI (`/docs`, `/redoc`)

## 프로젝트 구조
```text
korail-backend/
├── app/
│   ├── main.py                  # FastAPI 앱 엔트리포인트, CORS, 예외 핸들러, 라우터 등록
│   ├── core/
│   │   ├── config.py            # 환경변수 설정 (CORS, JWT, DB)
│   │   ├── database.py          # Prisma Async 클라이언트 연결 관리
│   │   ├── exceptions.py        # 공통 에러 응답 핸들러
│   │   ├── responses.py         # 공통 성공 응답 포맷 ({ success, data, message })
│   │   ├── security.py          # JWT 발급/검증 및 X-Test-User-Id 인증 의존성
│   │   └── ws_manager.py        # 1:1 실시간 채팅 WebSocket ConnectionManager
│   ├── schemas/                 # 도메인별 Pydantic DTO
│   ├── services/                # 도메인별 비즈니스 로직
│   └── routers/                 # /api/v1 컨트롤러 (A~G 도메인)
├── prisma/
│   ├── schema.prisma            # PostgreSQL DB 스키마 정의
│   └── seed.py                  # 초기 시드 데이터 스크립트
├── docs/
│   ├── ERD.md                   # DB ERD 및 테이블 명세
│   └── API_SPEC.md              # 전체 API 명세표 및 curl / WebSocket 예시
├── docker-compose.yml           # 로컬 PostgreSQL 실행용
├── requirements.txt
└── .env.example
```

## 빠른 시작 (Quick Start)

### 1. 환경변수 준비
```bash
cp .env.example .env
# .env 파일의 CORS_ORIGINS에 Netlify 배포 주소를 반영하세요.
```

### 2. PostgreSQL 실행 (Docker)
```bash
docker compose up -d
```

### 3. Python 가상환경 & 패키지 설치
```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 4. Prisma 클라이언트 생성, DB 스키마 반영 및 시드 데이터 주입
```bash
prisma generate
prisma db push
python prisma/seed.py
```

### 5. 서버 실행
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- Swagger UI: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## 문서 바로가기
- [DB ERD 및 테이블 스키마](docs/ERD.md)
- [API 명세표 및 cURL / WebSocket 예시](docs/API_SPEC.md)
