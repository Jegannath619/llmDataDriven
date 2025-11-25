import os
from google.cloud import aiplatform
from app.config import settings

def train_model(
    project_id: str = settings.PROJECT_ID,
    location: str = settings.LOCATION,
    training_data_path: str = "tuning_data.jsonl",
    model_display_name: str = "sql-agent-tuned-v1"
):
    """
    Submits a Supervised Tuning job to Vertex AI.
    """
    aiplatform.init(project=project_id, location=location)

    # Note: In a real scenario, you need to upload the JSONL to GCS first.
    # gcs_uri = upload_to_gcs(training_data_path)
    gcs_uri = f"gs://{settings.BIGQUERY_DATASET}/tuning/{training_data_path}" # Mock GCS path

    print(f"Submitting tuning job for {model_display_name} with data from {gcs_uri}...")
    
    # This is a mock call as we don't want to actually incur costs/wait hours in this demo
    # job = aiplatform.sft.SupervisedTuningJob.create(
    #     source_model="gemini-1.0-pro-002",
    #     train_dataset=gcs_uri,
    #     tuned_model_display_name=model_display_name
    # )
    
    print("Tuning job submitted (Mock).")
    print(f"Job ID: 1234567890")
    print(f"Once complete, update TUNED_MODEL_ENDPOINT in config.py with the new endpoint resource name.")

if __name__ == "__main__":
    train_model()
