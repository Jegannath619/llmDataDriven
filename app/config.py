import os
from pydantic import BaseSettings

class Settings(BaseSettings):
    PROJECT_ID: str = "your-project-id"
    LOCATION: str = "us-central1"
    BIGQUERY_DATASET: str = "analytics"
    VECTOR_SEARCH_INDEX_ENDPOINT: str = ""
    DEPLOYED_INDEX_ID: str = ""
    TUNED_MODEL_ENDPOINT: str = "" # Resource name of the tuned model, e.g., projects/.../locations/.../endpoints/...
    
    class Config:
        env_file = ".env"

settings = Settings()
