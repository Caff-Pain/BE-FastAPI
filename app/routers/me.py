from datetime import datetime, timezone
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from app.db import DbSession
from app.deps import get_current_user_id
from app.models import UserProfile
from app.schemas import Profile
from app.security import decrypt_health, encrypt_health


# Me 라우터
router = APIRouter(
    prefix="/me",
    tags=["me"]
)


# UserID
UserId = Annotated[int, Depends(get_current_user_id)]


# 건강 정보 동의 문구 버전. 문구를 바꾸면 날짜도 바꾸기
CONSENT_VERSION = "2026-12-26"


# 프로필 조회 엔드포인트
@router.get("/profile")
def read_profile(user_id: UserId, db: DbSession) -> Profile:
    row = db.get(UserProfile, user_id)
    if row is None:
        raise HTTPException(404, "프로필이 없습니다.")

    health = decrypt_health(row.health_encrypted) if row.health_encrypted else {}
    return Profile(
        birth_year=row.birth_year,
        health_consent=row.consent_at is not None,
        sugar_goal_g=row.sugar_goal_g,
        caffeine_goal_mg=row.caffeine_goal_mg,
        **health,
    )


# 프로필 저장 엔드포인트
@router.put("/profile")
def save_profile(body: Profile, user_id: UserId, db: DbSession) -> Profile:
    has_health = body.diabetes != "no_answer" or bool(body.allergies)
    if has_health and not body.health_consent:
        raise HTTPException(403, "건강 정보 동의가 필요합니다.")

    # 있으면 수정, 없으면 새로 만들기
    row = db.get(UserProfile, user_id)
    if row is None:
        row = UserProfile(user_id=user_id)
        db.add(row)

    row.birth_year = body.birth_year
    row.sugar_goal_g = body.sugar_goal_g
    row.caffeine_goal_mg = body.caffeine_goal_mg

    if body.health_consent:
        # 처음 동의했거나 문구가 바뀌었을 때만 동의 시각 기록
        if row.consent_at is None or row.consent_version != CONSENT_VERSION:
            row.consent_at = datetime.now(timezone.utc)
            row.consent_version = CONSENT_VERSION
        row.health_encrypted = encrypt_health(
            {"diabetes": body.diabetes, "allergies": body.allergies}
        )
    else:
        # 동의하지 않았거나 철회하면 건강 정보도 삭제
        row.consent_at = None
        row.consent_version = None
        row.health_encrypted = None

    db.commit()
    return body


# 프로필 삭제 엔드포인트
@router.delete("/profile", status_code=204)
def delete_profile(user_id: UserId, db: DbSession) -> None:
    row = db.get(UserProfile, user_id)
    if row is not None:
        db.delete(row)
        db.commit()