from typing import Dict, Any, List
import json
import os
import numpy as np
from vertexai.generative_models import GenerativeModel
from vertexai.language_models import TextEmbeddingModel
from app.tools.bigquery import BigQueryTool

class SchemaEnricher:
    def __init__(self):
        self.bq_tool = BigQueryTool()
        self.model = GenerativeModel("gemini-pro")
        self.embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")
        self.cache_file = "schema_cache.json"

    def _get_embedding(self, text: str) -> List[float]:
        embeddings = self.embedding_model.get_embeddings([text])
        return embeddings[0].values

    def get_enriched_schema(self, table_id: str) -> str:
        # 1. Check Cache
        cache = {}
        if os.path.exists(self.cache_file):
            with open(self.cache_file, "r") as f:
                cache = json.load(f)
            if table_id in cache and "description" in cache[table_id]:
                return cache[table_id]["description"]

        # 2. Get Raw Schema
        raw_schema = self.bq_tool.get_schema(table_id)

        # 3. Generate Description using Gemini
        prompt = f"""
        You are a database expert. I will provide a raw database schema. 
        Your task is to generate a semantically rich description for the table and its columns to help a Data Analyst understand the data.
        
        Raw Schema:
        {raw_schema}
        
        Output Format:
        Table Description: [Description]
        Columns:
        - [Column Name]: [Semantic Description]
        ...
        """
        
        response = self.model.generate_content(prompt)
        enriched_description = response.text.strip()
        
        # 4. Vectorize Description
        embedding = self._get_embedding(enriched_description)

        # 5. Update Cache
        if table_id not in cache:
            cache[table_id] = {}
        
        cache[table_id]["description"] = enriched_description
        cache[table_id]["embedding"] = embedding
        
        with open(self.cache_file, "w") as f:
            json.dump(cache, f)
            
        return enriched_description

    def search_relevant_tables(self, query: str, top_k: int = 3) -> str:
        if not os.path.exists(self.cache_file):
            # Fallback if no cache: just return the default table for demo
            # In production, we'd ensure cache is populated or fetch on demand
            return self.get_enriched_schema("analytics.sales")

        with open(self.cache_file, "r") as f:
            cache = json.load(f)
            
        query_embedding = self._get_embedding(query)
        
        scores = []
        for table_id, data in cache.items():
            if "embedding" in data:
                # Cosine Similarity
                vec1 = np.array(query_embedding)
                vec2 = np.array(data["embedding"])
                score = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
                scores.append((score, table_id, data["description"]))
        
        # Sort by score desc
        scores.sort(key=lambda x: x[0], reverse=True)
        
        # Return top_k descriptions
        top_results = scores[:top_k]
        context = []
        for score, table_id, desc in top_results:
            context.append(f"Table: {table_id}\n{desc}")
            
        return "\n\n".join(context)
