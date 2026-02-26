#Pydantic validation (title, url, source)
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class NewsArticle(BaseModel):
    title: str
    url: str
    source: str
    published_at: Optional[datetime] = None
    category: Optional[str] = "general"

class NewsResponse(BaseModel):
    articles: list[NewsArticle]
    total: int
    sources: list[str]
