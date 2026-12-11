from datetime import date
from typing import List, Optional, Tuple
from prisma.models import MatePost, TravelProfile, User

from app.core.database import db
from app.core.exceptions import AppException
from app.schemas.mate import (
    AiDraftRequest,
    AiDraftResponse,
    MatePostCreateRequest,
    TripPostDetailOut,
    TripPostOut,
)

WAKE_UP_LABELS = {
    "morning": "아침형",
    "night": "저녁형",
    "flex": "유연형",
}


def _to_post_out(p: MatePost) -> TripPostOut:
    return TripPostOut(
        id=p.id,
        authorId=p.authorId,
        title=p.title,
        desc=p.desc,
        nickname=p.nickname,
        ageGroup=p.ageGroup,
        gender=p.gender,
        start=p.start,
        end=p.end,
        daysText=p.daysText,
        region=p.region,
        period=p.period,
        people=p.people,
        intensity=p.intensity,
        budget=p.budget,
        purpose=p.purpose,
        mateTypes=list(p.mateTypes or []),
        companionSummary=p.companionSummary,
        authorTags=list(p.authorTags or []),
        purposeImages=list(p.purposeImages or []),
        createdAt=p.createdAt.isoformat(),
    )


def _compute_match(
    my_profile: Optional[TravelProfile],
    author_profile: Optional[TravelProfile],
    post: MatePost,
) -> Tuple[Optional[int], List[str]]:
    if not my_profile:
        return None, []

    score = 55  # base compatibility
    matched: List[str] = []

    my_tags = set()
    my_tags.add(my_profile.mbti.upper())
    my_tags.add(WAKE_UP_LABELS.get(my_profile.wakeUp, my_profile.wakeUp))
    my_tags.update(my_profile.food or [])
    my_tags.update(my_profile.etc or [])

    post_tag_set = set(post.authorTags or [])

    # Compare with author profile if available
    if author_profile:
        if my_profile.wakeUp == author_profile.wakeUp:
            score += 12
            matched.append(f"기상 스타일 일치 ({WAKE_UP_LABELS.get(my_profile.wakeUp, my_profile.wakeUp)})")

        common_food = set(my_profile.food or []) & set(author_profile.food or [])
        if common_food:
            score += min(15, len(common_food) * 7)
            matched.append(f"음식 취향 일치 ({', '.join(sorted(common_food))})")

        common_etc = set(my_profile.etc or []) & set(author_profile.etc or [])
        if common_etc:
            score += min(12, len(common_etc) * 6)
            matched.append(f"생활 습관 일치 ({', '.join(sorted(common_etc))})")

        if my_profile.mbti[0] == author_profile.mbti[0] or my_profile.mbti[1:] == author_profile.mbti[1:]:
            score += 6
            matched.append(f"MBTI 성향 유사 ({my_profile.mbti} ↔ {author_profile.mbti})")
    else:
        overlap = my_tags & post_tag_set
        if overlap:
            score += min(35, len(overlap) * 10)
            for tag in sorted(overlap):
                matched.append(f"태그 일치 ({tag})")

    if my_profile.region and my_profile.region in post.region:
        score += 5
        matched.append(f"관심 지역 일치 ({my_profile.region})")

    return min(99, score), matched


async def list_posts(
    region: Optional[str] = None,
    period: Optional[str] = None,
    people: Optional[str] = None,
) -> List[TripPostOut]:
    where: dict = {}
    if region:
        where["region"] = {"contains": region.strip()}
    if period:
        where["period"] = period.strip()
    if people:
        where["people"] = people.strip()

    posts = await db.matepost.find_many(where=where, order={"createdAt": "desc"})
    return [_to_post_out(p) for p in posts]


async def get_post_detail(post_id: str, viewer: Optional[User]) -> TripPostDetailOut:
    post = await db.matepost.find_unique(
        where={"id": post_id},
        include={"author": {"include": {"profile": True}}},
    )
    if not post:
        raise AppException(404, "POST_NOT_FOUND", "해당 메이트 모집글을 찾을 수 없습니다.")

    my_profile = None
    if viewer:
        my_profile = await db.travelprofile.find_unique(where={"userId": viewer.id})

    author_profile = post.author.profile if post.author else None
    match_score, matched_items = _compute_match(my_profile, author_profile, post)

    base = _to_post_out(post)
    return TripPostDetailOut(
        **base.model_dump(),
        matchScore=match_score,
        matchedItems=matched_items,
    )


def generate_ai_draft(req: AiDraftRequest) -> AiDraftResponse:
    s1 = req.step1
    s2 = req.step2

    mate_types_text = ", ".join(s2.mateTypes) if s2.mateTypes else "편안하게 소통하는 분"
    date_part = f"({s1.start} ~ {s1.end})" if s1.start and s1.end else f"({s1.period})"

    title = f"[{s1.region}] {s1.period} {s1.purpose} 기차여행 메이트 구해요! ({s1.people})"
    companion_summary = " · ".join(
        part
        for part in [
            s2.preferredAgeGroup,
            f"성별 {s2.preferredGender}",
            s2.smoking,
            s2.drinking,
            f"{s1.intensity} 일정",
        ]
        if part
    )

    desc_lines = [
        f"안녕하세요! {date_part} 일정으로 {s1.region} 기차여행 함께하실 메이트를 찾고 있어요.",
        f"이번 여행의 핵심 테마는 '{s1.purpose}'이고, 전체 일정 강도는 '{s1.intensity}', 예상 예산은 1인 기준 {s1.budget} 정도로 생각하고 있습니다.",
        f"선호하는 동행 스타일은 '{mate_types_text}'이며, 서로 배려하면서 즐거운 추억 만들었으면 좋겠습니다.",
    ]
    if s2.extraNote:
        desc_lines.append(f"참고사항: {s2.extraNote}")
    desc_lines.append("편하게 매칭 신청 주시면 채팅으로 세부 기차 시간표와 코스를 함께 조율해요!")

    suggested_tags = [s1.purpose, s1.intensity, s1.period]
    if s2.smoking and "비흡연" in s2.smoking:
        suggested_tags.append("금연")
    suggested_tags.extend(s2.mateTypes[:2])

    return AiDraftResponse(
        title=title,
        desc="\n\n".join(desc_lines),
        companionSummary=companion_summary,
        suggestedTags=suggested_tags,
    )


def _derive_age_group(birth: str) -> str:
    try:
        birth_year = int(birth.split("-")[0])
        age = date.today().year - birth_year
        decade = (age // 10) * 10
        part = "초반" if age % 10 <= 3 else ("중반" if age % 10 <= 6 else "후반")
        return f"{decade}대 {part}"
    except Exception:
        return "20대 후반"


async def create_post(user: User, req: MatePostCreateRequest) -> TripPostOut:
    profile = await db.travelprofile.find_unique(where={"userId": user.id})

    nickname = req.nickname or (profile.nickname if profile else user.name)
    age_group = req.ageGroup or (_derive_age_group(profile.birth) if profile else "20대 후반")
    gender = req.gender or (profile.gender if profile else "ANY")

    author_tags = list(req.authorTags)
    if not author_tags and profile:
        author_tags = [
            profile.mbti,
            WAKE_UP_LABELS.get(profile.wakeUp, profile.wakeUp),
            *(profile.food[:2] if profile.food else []),
            *(profile.etc[:2] if profile.etc else []),
        ]

    companion_summary = req.companionSummary or f"{age_group} · {req.intensity} 일정 · {req.purpose}"

    post = await db.matepost.create(
        data={
            "authorId": user.id,
            "title": req.title,
            "desc": req.desc,
            "nickname": nickname,
            "ageGroup": age_group,
            "gender": gender,
            "start": req.start,
            "end": req.end,
            "daysText": req.daysText,
            "region": req.region,
            "period": req.period,
            "people": req.people,
            "intensity": req.intensity,
            "budget": req.budget,
            "purpose": req.purpose,
            "mateTypes": req.mateTypes,
            "companionSummary": companion_summary,
            "authorTags": author_tags,
            "purposeImages": req.purposeImages,
        }
    )
    return _to_post_out(post)


async def apply_match(user: User, post_id: str) -> dict:
    post = await db.matepost.find_unique(where={"id": post_id})
    if not post:
        raise AppException(404, "POST_NOT_FOUND", "매칭할 모집글을 찾을 수 없습니다.")

    if post.authorId == user.id:
        raise AppException(400, "CANNOT_MATCH_OWN_POST", "본인이 작성한 모집글에는 매칭을 신청할 수 없습니다.")

    match = await db.matematch.upsert(
        where={"postId_applicantId": {"postId": post.id, "applicantId": user.id}},
        data={
            "create": {
                "postId": post.id,
                "applicantId": user.id,
                "status": "MATCHED",
            },
            "update": {},
        },
    )

    # Find or create 1:1 chat room
    room = await db.chatroom.find_first(
        where={
            "postId": post.id,
            "OR": [
                {"userAId": post.authorId, "userBId": user.id},
                {"userAId": user.id, "userBId": post.authorId},
            ],
        }
    )

    if not room:
        welcome_text = f"'{post.title}' 모집글에서 매칭이 완료되었습니다. 즐거운 여행 이야기를 나눠보세요!"
        room = await db.chatroom.create(
            data={
                "postId": post.id,
                "userAId": post.authorId,
                "userBId": user.id,
                "lastText": welcome_text,
            }
        )
        await db.chatmessage.create(
            data={
                "roomId": room.id,
                "senderId": None,
                "isSystem": True,
                "text": welcome_text,
            }
        )

    return {
        "matchId": match.id,
        "postId": post.id,
        "roomId": room.id,
        "status": match.status,
    }
