from fastapi import APIRouter, HTTPException
from app.auth.deps import UserId
from app.core.db import DbSession
from app.profile import service
from app.profile.schemas import Profile


# Me 라우터
router = APIRouter(
    prefix="/me",
    tags=["me"]
)


# 프로필 조회 엔드포인트
@router.get("/profile")
def read_profile(user_id: UserId, db: DbSession) -> Profile:
    profile = service.get_profile(db, user_id)
    if profile is None:
        raise HTTPException(404, "프로필이 없습니다.")
    return profile


# 프로필 저장 엔드포인트
@router.put("/profile")
def save_profile(body: Profile, user_id: UserId, db: DbSession) -> Profile:
    try:
        service.save_profile(db, user_id, body)
    except service.ConsentRequiredError:
        raise HTTPException(403, "건강 정보 동의가 필요합니다.")
    return body


# 프로필 삭제 엔드포인트
@router.delete("/profile", status_code=204)
def delete_profile(user_id: UserId, db: DbSession) -> None:
    service.delete_profile(db, user_id)
