from google.cloud import bigquery
from typing import List, Dict, Any
from app.config import settings

class BigQueryTool:
    def __init__(self):
        self.client = bigquery.Client(project=settings.PROJECT_ID)

    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        try:
            query_job = self.client.query(query)
            results = query_job.result()
            return [dict(row) for row in results]
        except Exception as e:
            raise Exception(f"BigQuery execution error: {str(e)}")

    def get_schema(self, table_id: str) -> str:
        table = self.client.get_table(table_id)
        schema_str = []
        for schema_field in table.schema:
            schema_str.append(f"{schema_field.name}: {schema_field.field_type}")
        return "\n".join(schema_str)
