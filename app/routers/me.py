from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from app.deps import get_current_user_id
from app.schemas import Profile

router = APIRouter(prefix="/me", tags=["me"])
UserId = Annotated[int, Depends(get_current_user_id)]

profiles: dict[int, Profile] = {}  # 4단계에서 DB로 교체

@router.get("/profile")
def read_profile(user_id: UserId) -> Profile:
    if user_id not in profiles:
        raise HTTPException(404, "프로필이 없어요")
    return profiles[user_id]

@router.put("/profile")
def save_profile(body: Profile, user_id: UserId) -> Profile:
    has_health = body.diabetes != "no_answer" or bool(body.allergies)
    if has_health and not body.health_consent:
        raise HTTPException(403, "건강 정보 동의가 필요해요")
    profiles[user_id] = body
    return body

@router.delete("/profile", status_code=204)
def delete_profile(user_id: UserId) -> None:
    profiles.pop(user_id, None)