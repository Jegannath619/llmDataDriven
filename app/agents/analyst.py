from vertexai.generative_models import GenerativeModel
from app.tools.visualization_recommender import VisualizationRecommender
from app.config import settings
from typing import Any

class AnalystAgent:
    def __init__(self):
        self.model = GenerativeModel("gemini-pro")
        self.viz_recommender = VisualizationRecommender()

    async def synthesize(self, raw_data: str, source: str, query: str = "") -> str:
        prompt = f"""
        You are a senior data analyst. Synthesize a business-friendly answer based on the user's query and the provided data.
        
        User Query: {query}
        Data Source: {source}
        Raw Data: {raw_data}
        
        Provide a concise, insightful summary. If the data is a table, summarize the key findings.
        """
        
        response = self.model.generate_content(prompt)
        synthesis = response.text
        
        # Add visualization recommendation if data is structured
        try:
            import json
            # Try to parse as JSON (SQL results)
            data = json.loads(raw_data) if isinstance(raw_data, str) else raw_data
            if isinstance(data, list) and len(data) > 0:
                viz_rec = self.viz_recommender.recommend_visualization(query, data)
                return json.dumps({
                    "synthesis": synthesis,
                    "visualization": viz_rec
                })
        except:
            pass
        
        return synthesis
