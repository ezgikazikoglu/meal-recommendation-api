from pydantic import BaseModel

class RecommendationRequest(BaseModel):
    ingredients: list[str]

class User(BaseModel):
    username: str
    password: str