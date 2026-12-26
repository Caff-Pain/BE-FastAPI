from fastapi import FastAPI
from app.auth.router import router as auth_router
from app.catalog.router import router as catalog_router
from app.profile.router import router as profile_router


# FastAPI 객체 생성
app = FastAPI(
	title="아까 마신 거까지"
)


# 라우터 등록
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(catalog_router)
