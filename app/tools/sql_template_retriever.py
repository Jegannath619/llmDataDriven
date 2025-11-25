import json
import os
import numpy as np
from vertexai.language_models import TextEmbeddingModel
from app.tools.kg_extractor import KnowledgeGraphExtractor

class SQLTemplateRetriever:
    def __init__(self):
        self.embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")
        self.template_file = "sql_templates.json"
        self.kg_extractor = KnowledgeGraphExtractor()
        
        # Initialize with some dummy templates if file doesn't exist
        if not os.path.exists(self.template_file):
            self._initialize_defaults()

    def _initialize_defaults(self):
        defaults = [
            {
                "question": "What was the total revenue last month?",
                "sql": "SELECT SUM(revenue) FROM analytics.sales WHERE date >= DATE_SUB(CURRENT_DATE(), INTERVAL 1 MONTH)",
                "description": "Calculate total revenue for the last month."
            },
            {
                "question": "Top 5 selling products by quantity",
                "sql": "SELECT product_id, SUM(quantity) as total_qty FROM analytics.sales GROUP BY product_id ORDER BY total_qty DESC LIMIT 5",
                "description": "Find top selling products."
            }
        ]
        
        # Pre-calculate embeddings
        for item in defaults:
            item["embedding"] = self._get_embedding(item["question"])
            
        with open(self.template_file, "w") as f:
            json.dump(defaults, f)

    def _get_embedding(self, text: str) -> List[float]:
        embeddings = self.embedding_model.get_embeddings([text])
        return embeddings[0].values

    def retrieve_similar_templates(self, query: str, top_k: int = 2) -> str:
        if not os.path.exists(self.template_file):
            return ""

        with open(self.template_file, "r") as f:
            templates = json.load(f)
        
        # 1. Get base query embedding
        query_embedding = self._get_embedding(query)
        
        # 2. Expand query using Knowledge Graph
        expanded_queries = [query]
        entities_in_query = query.split()
        for word in entities_in_query:
            relationships = self.kg_extractor.query_relationships(word.capitalize())
            for rel in relationships:
                # Add related entities to search
                expanded_queries.append(f"{query} {rel['object']}")
                expanded_queries.append(f"{query} {rel['subject']}")
        
        # 3. Search with expanded queries
        all_scores = {}
        for expanded_query in expanded_queries[:5]:  # Limit expansion
            exp_embedding = self._get_embedding(expanded_query)
            
            for idx, item in enumerate(templates):
                if "embedding" in item:
                    vec1 = np.array(exp_embedding)
                    vec2 = np.array(item["embedding"])
                    score = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
                    
                    # Keep highest score for each template
                    if idx not in all_scores or score > all_scores[idx][0]:
                        all_scores[idx] = (score, item)
        
        # 4. Sort and return top-k
        sorted_scores = sorted(all_scores.values(), key=lambda x: x[0], reverse=True)
        top_results = sorted_scores[:top_k]
        
        context = []
        for score, item in top_results:
            context.append(f"Question: {item['question']}\nSQL: {item['sql']}")
            
        return "\n\n".join(context)
