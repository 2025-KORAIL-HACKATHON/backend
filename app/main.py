from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import connect_db, disconnect_db
from app.core.exceptions import register_exception_handlers
from app.core.responses import ok
from app.routers import auth, benefits, chat, mate, profile, recommend, services, tickets, trains


@asynccontextmanager
async def lifespan(_: FastAPI):
    await connect_db()
    yield
    await disconnect_db()


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "코레일톡 여행상품·패스 개선 모바일 웹앱(Next.js) 연동용 REST & 실시간 WebSocket API\n\n"
        "- 공통 성공 응답: `{ \"success\": true, \"data\": ..., \"message\": null }`\n"
        "- 공통 에러 응답: `{ \"success\": false, \"errorCode\": \"...\", \"message\": \"...\" }`\n"
        "- 인증: `Authorization: Bearer <JWT>` 또는 개발용 `X-Test-User-Id: user_demo_001`"
    ),
    version="1.0.0",
    debug=settings.DEBUG,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# CORS 설정 (localhost:3000 및 Netlify 배포 주소 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_origin_regex=settings.CORS_ORIGIN_REGEX or None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

# /api/v1 라우터 등록
api_prefix = settings.API_V1_PREFIX
app.include_router(auth.router, prefix=api_prefix)
app.include_router(profile.router, prefix=api_prefix)
app.include_router(trains.router, prefix=api_prefix)
app.include_router(services.router, prefix=api_prefix)
app.include_router(recommend.router, prefix=api_prefix)
app.include_router(tickets.router, prefix=api_prefix)
app.include_router(benefits.router, prefix=api_prefix)
app.include_router(mate.router, prefix=api_prefix)
app.include_router(chat.router, prefix=api_prefix)


@app.get("/health", tags=["System"], summary="헬스 체크")
async def health_check():
    return ok({"status": "healthy", "env": settings.APP_ENV})
