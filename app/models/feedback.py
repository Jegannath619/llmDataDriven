from pydantic import BaseModel
from typing import Optional

class FeedbackRequest(BaseModel):
    query_id: str
    feedback: str  # "positive" or "negative"
    sql_query: str
    user_query: str
    alternative_sql: Optional[str] = None  # User-provided correction
