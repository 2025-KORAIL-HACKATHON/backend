from typing import Optional
from fastapi import APIRouter, Depends, Query
from prisma.models import User

from app.core.responses import ok
from app.core.security import get_current_user, get_optional_user
from app.schemas.mate import AiDraftRequest, MatePostCreateRequest
from app.services import mate_service

router = APIRouter(prefix="/mate", tags=["F. ko-mate (여행 메이트 모집글 & 매칭)"])


@router.get("/posts", summary="모집글 목록 조회 및 필터링")
async def list_mate_posts(
    region: Optional[str] = Query(default=None, description="지역 필터 (예: 강릉)"),
    period: Optional[str] = Query(default=None, description="기간 필터 (예: 1박2일)"),
    people: Optional[str] = Query(default=None, description="인원 필터 (예: 2명)"),
):
    posts = await mate_service.list_posts(region=region, period=period, people=people)
    return ok([p.model_dump() for p in posts])


@router.post("/posts/ai-draft", summary="AI 모집글 제목·소개글 초안 생성")
async def create_ai_draft(body: AiDraftRequest):
    draft = mate_service.generate_ai_draft(body)
    return ok(draft.model_dump())


@router.post("/posts", summary="모집글 등록")
async def create_mate_post(
    body: MatePostCreateRequest,
    user: User = Depends(get_current_user),
):
    post = await mate_service.create_post(user, body)
    return ok(post.model_dump(), message="모집글이 등록되었습니다.")


@router.get("/posts/{postId}", summary="모집글 상세 조회 (매칭 점수·일치 항목 포함)")
async def get_mate_post_detail(
    postId: str,
    viewer: Optional[User] = Depends(get_optional_user),
):
    detail = await mate_service.get_post_detail(postId, viewer)
    return ok(detail.model_dump())


@router.post("/posts/{postId}/match", summary="매칭 신청 (1:1 채팅방 자동 생성)")
async def match_mate_post(
    postId: str,
    user: User = Depends(get_current_user),
):
    result = await mate_service.apply_match(user, postId)
    return ok(result, message="매칭이 완료되어 1:1 채팅방이 생성되었습니다.")
