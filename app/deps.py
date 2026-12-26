from typing import Annotated
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.db import DbSession
from app.models import User
from app.security import read_access_token


bearer = HTTPBearer()


# 로그인한 회원 번호 확인
def get_current_user_id(
    cred: Annotated[HTTPAuthorizationCredentials, Depends(bearer)],
    db: DbSession,
) -> int:
    try:
        user_id = read_access_token(cred.credentials)
    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(401, "다시 로그인해 주세요")

    if db.get(User, user_id) is None:
        raise HTTPException(401, "다시 로그인해 주세요")
    return user_id