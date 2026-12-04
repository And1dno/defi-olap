from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None
    role: str | None = None


class User(BaseModel):
    username: str
    role: str


from datetime import date


class ProtocolOut(BaseModel):
    protocol_key: int
    slug: str
    name: str
    category: str


class TVLPoint(BaseModel):
    date: date
    value: float


class TVLResponse(BaseModel):
    slug: str
    granularity: str
    points: list[TVLPoint]


class ComparePoint(BaseModel):
    date: date
    values: dict[str, float]  # slug -> value


class CompareResponse(BaseModel):
    metric: str
    dates: list[date]
    series: dict[str, list[float | None]]  # slug -> list of values aligned by date
