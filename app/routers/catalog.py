from fastapi import APIRouter

router = APIRouter(prefix="/catalog", tags=["catalog"])

@router.get("")
def read_catalog():
    return {
        "source": "출처: GenRank.com",
        "week": "예시",
        "drinks": [{
            "id": 1, "brand": "B 브랜드", "name": "디카페인 아메리카노",
            "size_ml": 355, "hot": True, "sugar_g": 0, "caffeine_mg": 10,
            "allergens": [],           # 빈 목록 = 표시에 없음, null = 정보 없음
            "checked_at": "2026-12-26",
            "ai_mentions": 5,
        }],
    }