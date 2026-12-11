from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import Header, Query
from jose import JWTError, jwt
from prisma.models import User

from app.core.config import settings
from app.core.database import db
from app.core.exceptions import AppException


def create_access_token(user_id: str, email: str, expires_delta: Optional[timedelta] = None) -> str:
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload = {
        "sub": user_id,
        "email": email,
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except JWTError as exc:
        raise AppException(401, "INVALID_TOKEN", "유효하지 않거나 만료된 토큰입니다.") from exc


async def _ensure_test_user(user_id: str) -> User:
    user = await db.user.find_unique(where={"id": user_id})
    if user:
        return user
    return await db.user.create(
        data={
            "id": user_id,
            "email": f"{user_id}@korail-dev.local",
            "name": "코레일 테스트유저",
            "isVerified": False,
        }
    )


async def resolve_user_from_credentials(
    authorization: Optional[str] = None,
    test_user_id: Optional[str] = None,
    required: bool = True,
) -> Optional[User]:
    # 1. Bearer JWT Token
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if not user_id:
            raise AppException(401, "INVALID_TOKEN", "토큰에 사용자 정보가 없습니다.")
        user = await db.user.find_unique(where={"id": user_id})
        if not user:
            raise AppException(401, "USER_NOT_FOUND", "사용자를 찾을 수 없습니다.")
        return user

    # 2. Dev/Test User Header (X-Test-User-Id)
    if settings.ALLOW_TEST_USER_HEADER and test_user_id:
        return await _ensure_test_user(test_user_id.strip())

    if required:
        raise AppException(
            401,
            "UNAUTHORIZED",
            "인증이 필요합니다. Authorization: Bearer <token> 또는 개발용 X-Test-User-Id 헤더를 전달해 주세요.",
        )
    return None


async def get_current_user(
    authorization: Optional[str] = Header(default=None, alias="Authorization"),
    x_test_user_id: Optional[str] = Header(default=None, alias="X-Test-User-Id"),
) -> User:
    user = await resolve_user_from_credentials(
        authorization=authorization,
        test_user_id=x_test_user_id,
        required=True,
    )
    assert user is not None
    return user


async def get_optional_user(
    authorization: Optional[str] = Header(default=None, alias="Authorization"),
    x_test_user_id: Optional[str] = Header(default=None, alias="X-Test-User-Id"),
) -> Optional[User]:
    return await resolve_user_from_credentials(
        authorization=authorization,
        test_user_id=x_test_user_id,
        required=False,
    )


async def get_ws_user(
    token: Optional[str] = Query(default=None),
    test_user_id: Optional[str] = Query(default=None, alias="testUserId"),
) -> User:
    auth_header = f"Bearer {token}" if token else None
    user = await resolve_user_from_credentials(
        authorization=auth_header,
        test_user_id=test_user_id,
        required=True,
    )
    assert user is not None
    return user
