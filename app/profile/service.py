from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.profile.crypto import decrypt_health, encrypt_health
from app.profile.models import UserProfile
from app.profile.schemas import Profile


# 건강 정보 동의 문구 버전. 문구를 바꾸면 날짜도 바꾸기
CONSENT_VERSION = "2026-12-26"


# 건강 정보 동의가 없을 때
class ConsentRequiredError(Exception):
    pass


# 프로필 조회. 없으면 None
def get_profile(db: Session, user_id: int) -> Profile | None:
    row = db.get(UserProfile, user_id)
    if row is None:
        return None

    health = decrypt_health(row.health_encrypted) if row.health_encrypted else {}
    return Profile(
        birth_year=row.birth_year,
        health_consent=row.consent_at is not None,
        sugar_goal_g=row.sugar_goal_g,
        caffeine_goal_mg=row.caffeine_goal_mg,
        **health,
    )


# 동의 여부에 따라 건강 정보 저장 또는 삭제
def apply_health(row: UserProfile, body: Profile) -> None:
    if not body.health_consent:
        row.consent_at = None
        row.consent_version = None
        row.health_encrypted = None
        return

    # 처음 동의했거나 문구가 바뀌었을 때만 동의 시각 기록
    if row.consent_at is None or row.consent_version != CONSENT_VERSION:
        row.consent_at = datetime.now(timezone.utc)
        row.consent_version = CONSENT_VERSION
    row.health_encrypted = encrypt_health(
        {"diabetes": body.diabetes, "allergies": body.allergies}
    )


# 프로필 저장
def save_profile(db: Session, user_id: int, body: Profile) -> None:
    has_health = body.diabetes != "no_answer" or bool(body.allergies)
    if has_health and not body.health_consent:
        raise ConsentRequiredError

    # 있으면 수정, 없으면 새로 만들기
    row = db.get(UserProfile, user_id)
    if row is None:
        row = UserProfile(user_id=user_id)
        db.add(row)

    row.birth_year = body.birth_year
    row.sugar_goal_g = body.sugar_goal_g
    row.caffeine_goal_mg = body.caffeine_goal_mg
    apply_health(row, body)
    db.commit()


# 프로필 삭제
def delete_profile(db: Session, user_id: int) -> None:
    row = db.get(UserProfile, user_id)
    if row is not None:
        db.delete(row)
        db.commit()
