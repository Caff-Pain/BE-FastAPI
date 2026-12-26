from fastapi import FastAPI
from app.routers import catalog, me


# FastAPI 객체 생성
app = FastAPI(
	title="아까 마신 거까지"
)


# 라우터 등록
app.include_router(me.router)
app.include_router(catalog.router)