from datetime import datetime, timezone
from typing import Optional
from prisma.models import User

from app.core.database import db
from app.core.security import create_access_token
from app.schemas.profile import DevLoginRequest, TravelProfileIn, TravelProfileOut, VerifyRequest


async def dev_login(req: DevLoginRequest) -> dict:
    user: Optional[User] = None
    if req.userId:
        user = await db.user.find_unique(where={"id": req.userId})
    if not user:
        user = await db.user.find_unique(where={"email": req.email})

    if not user:
        create_data: dict = {
            "email": req.email,
            "name": req.name,
            "isVerified": False,
        }
        if req.userId:
            create_data["id"] = req.userId
        user = await db.user.create(data=create_data)

    token = create_access_token(user_id=user.id, email=user.email)
    return {
        "accessToken": token,
        "tokenType": "Bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "isVerified": user.isVerified,
        },
    }


async def get_verification_status(user: User) -> dict:
    return {
        "userId": user.id,
        "isVerified": user.isVerified,
        "verifiedAt": user.verifiedAt.isoformat() if user.verifiedAt else None,
    }


async def complete_verification(user: User, req: Optional[VerifyRequest] = None) -> dict:
    now = datetime.now(timezone.utc)
    update_data: dict = {
        "isVerified": True,
        "verifiedAt": now,
    }
    if req and req.name:
        update_data["name"] = req.name

    updated = await db.user.update(where={"id": user.id}, data=update_data)
    return {
        "userId": updated.id,
        "isVerified": updated.isVerified,
        "verifiedAt": updated.verifiedAt.isoformat() if updated.verifiedAt else None,
    }


async def get_my_profile(user: User) -> Optional[TravelProfileOut]:
    profile = await db.travelprofile.find_unique(where={"userId": user.id})
    if not profile:
        return None
    return TravelProfileOut(
        id=profile.id,
        userId=profile.userId,
        name=profile.name,
        nickname=profile.nickname,
        gender=profile.gender,  # type: ignore[arg-type]
        birth=profile.birth,
        region=profile.region,
        intro=profile.intro,
        mbti=profile.mbti,
        wakeUp=profile.wakeUp,  # type: ignore[arg-type]
        food=list(profile.food),
        etc=list(profile.etc),
        avatarSeed=profile.avatarSeed,
        updatedAt=profile.updatedAt.isoformat(),
    )


async def upsert_my_profile(user: User, data: TravelProfileIn) -> TravelProfileOut:
    payload = {
        "name": data.name,
        "nickname": data.nickname,
        "gender": data.gender,
        "birth": data.birth,
        "region": data.region,
        "intro": data.intro,
        "mbti": data.mbti.upper(),
        "wakeUp": data.wakeUp,
        "food": data.food,
        "etc": data.etc,
        "avatarSeed": data.avatarSeed,
    }

    profile = await db.travelprofile.upsert(
        where={"userId": user.id},
        data={
            "create": {"userId": user.id, **payload},
            "update": payload,
        },
    )
    return TravelProfileOut(
        id=profile.id,
        userId=profile.userId,
        name=profile.name,
        nickname=profile.nickname,
        gender=profile.gender,  # type: ignore[arg-type]
        birth=profile.birth,
        region=profile.region,
        intro=profile.intro,
        mbti=profile.mbti,
        wakeUp=profile.wakeUp,  # type: ignore[arg-type]
        food=list(profile.food),
        etc=list(profile.etc),
        avatarSeed=profile.avatarSeed,
        updatedAt=profile.updatedAt.isoformat(),
    )
