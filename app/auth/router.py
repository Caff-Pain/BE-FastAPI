import logging
import secrets
from typing import Annotated
from fastapi import APIRouter, Cookie, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse, Response
from app.auth import kakao, service
from app.auth.schemas import CodeIn, TokenOut
from app.core.config import settings
from app.core.db import DbSession


# Auth 라우터
router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

log = logging.getLogger("uvicorn.error")
COOKIE = "kakao_state"
COOKIE_PATH = "/auth/kakao"


# 카카오 로그인 화면으로 보내기
@router.get("/kakao/login")
def kakao_login() -> Response:
    state = secrets.token_urlsafe(32)
    res = RedirectResponse(kakao.login_url(state), status_code=302)
    res.set_cookie(
        COOKIE, state, max_age=600, path=COOKIE_PATH,
        httponly=True, samesite="lax",
        secure=settings.kakao_redirect_uri.startswith("https://"),
    )
    return res


# 카카오에서 돌아오는 곳
@router.get("/kakao/callback")
def kakao_callback(
    db: DbSession,
    code: str | None = None,
    state: str | None = None,
    kakao_state: Annotated[str | None, Cookie()] = None,
) -> Response:
    # 내가 시작한 로그인이 맞는지 확인
    if not state or not kakao_state or not secrets.compare_digest(
        state.encode(), kakao_state.encode()
    ):
        raise HTTPException(400, "로그인 요청을 확인할 수 없어요. 처음부터 다시 해 주세요")
    if not code:
        raise HTTPException(400, "카카오 로그인이 취소됐어요")

    try:
        kakao_id, nickname = kakao.fetch_user(code)
    except kakao.KakaoError as e:
        log.warning("카카오 로그인 실패: %s", e)
        raise HTTPException(502, "카카오 로그인에 실패했어요")

    login_code = service.login_with_kakao(db, kakao_id, nickname)

    # 앱을 만들면 앱으로 돌려보내도록 바꾸기
    res = JSONResponse({"code": login_code})
    res.delete_cookie(COOKIE, path=COOKIE_PATH)
    return res


# 일회용 코드를 로그인 토큰으로 바꾸기
@router.post("/exchange")
def exchange(body: CodeIn, db: DbSession) -> TokenOut:
    token = service.exchange_code(db, body.code)
    if token is None:
        raise HTTPException(401, "로그인 코드가 만료됐어요. 다시 로그인해 주세요")
    return TokenOut(access_token=token)
