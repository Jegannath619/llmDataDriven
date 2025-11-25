from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from app.agents.router import RouterAgent
from app.config import settings
from app.models.feedback import FeedbackRequest
import json
import os

app = FastAPI(title="LLM Data Analysis Agent")

class QueryRequest(BaseModel):
    query: str
    session_id: Optional[str] = None

class QueryResponse(BaseModel):
    response: str
    source: str  # "sql", "rag", or "general"
    metadata: Optional[Dict[str, Any]] = None

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    try:
        router = RouterAgent()
        response = await router.route_and_execute(request.query)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/feedback")
async def submit_feedback(feedback: FeedbackRequest):
    # Store feedback for RLHF training
    feedback_file = "feedback_data.jsonl"
    
    feedback_entry = {
        "query_id": feedback.query_id,
        "user_query": feedback.user_query,
        "generated_sql": feedback.sql_query,
        "feedback": feedback.feedback,
        "alternative_sql": feedback.alternative_sql
    }
    
    with open(feedback_file, "a") as f:
        f.write(json.dumps(feedback_entry) + "\n")
    
    return {"status": "success", "message": "Feedback recorded"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
