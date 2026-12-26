from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, field_validator


# 식약처 22종 가운데 일부. 나머지도 같은 방식으로 추가
Allergen = Literal["우유", "대두", "밀", "땅콩", "호두", "잣", "알류", "복숭아"]


# 프로필 클래스
class Profile(BaseModel):
    birth_year: int
    health_consent: bool = False
    diabetes: Literal["none", "pre", "yes", "no_answer"] = "no_answer"
    allergies: list[Allergen] = []
    sugar_goal_g: int | None = Field(default=None, ge=0, le=200)
    caffeine_goal_mg: int | None = Field(default=None, ge=0, le=400)

    # 연도만으로는 생일이 지났는지 몰라 만 14세가 확실한 경우만 허용함
    @field_validator("birth_year")
    @classmethod
    def check_age(cls, v: int) -> int:
        gap = date.today().year - v
        if gap < 15 or gap > 120:
            raise ValueError("만 14세 이상만 가입할 수 있어요")
        return v