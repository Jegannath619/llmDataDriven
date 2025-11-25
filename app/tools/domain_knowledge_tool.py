from typing import List, Dict, Any
import json
import os
import numpy as np
from vertexai.language_models import TextEmbeddingModel

class DomainKnowledgeTool:
    def __init__(self):
        self.embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")
        self.knowledge_file = "domain_knowledge.json"
        
        if not os.path.exists(self.knowledge_file):
            self._initialize_defaults()

    def _initialize_defaults(self):
        defaults = [
            {
                "topic": "Revenue Recognition",
                "content": "Revenue is recognized when control of the goods or services is transferred to the customer. Returns must be deducted from gross sales to calculate net revenue.",
                "source": "GAAP Standard ASC 606"
            },
            {
                "topic": "Churn Definition",
                "content": "A customer is considered churned if they have not made a purchase in the last 90 days. Inactive accounts are excluded from the active user base.",
                "source": "Company Policy 2024"
            }
        ]
        
        for item in defaults:
            item["embedding"] = self._get_embedding(item["content"])
            
        with open(self.knowledge_file, "w") as f:
            json.dump(defaults, f)

    def _get_embedding(self, text: str) -> List[float]:
        embeddings = self.embedding_model.get_embeddings([text])
        return embeddings[0].values

    def retrieve_domain_knowledge(self, query: str, top_k: int = 2) -> str:
        if not os.path.exists(self.knowledge_file):
            return ""

        with open(self.knowledge_file, "r") as f:
            knowledge_base = json.load(f)
            
        query_embedding = self._get_embedding(query)
        
        scores = []
        for item in knowledge_base:
            if "embedding" in item:
                vec1 = np.array(query_embedding)
                vec2 = np.array(item["embedding"])
                score = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
                scores.append((score, item))
        
        scores.sort(key=lambda x: x[0], reverse=True)
        top_results = scores[:top_k]
        
        context = []
        for score, item in top_results:
            context.append(f"Source: {item['source']}\nRule: {item['content']}")
            
        return "\n\n".join(context)
