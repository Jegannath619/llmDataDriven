from typing import Dict, Any, List
import json
from vertexai.generative_models import GenerativeModel
from app.tools.kg_extractor import KnowledgeGraphExtractor

class VisualizationRecommender:
    def __init__(self):
        self.model = GenerativeModel("gemini-pro")
        self.kg_extractor = KnowledgeGraphExtractor()

    def recommend_visualization(self, query: str, sql_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Recommend appropriate visualization based on query semantics and data structure.
        Uses Knowledge Graph to understand entity types and relationships.
        """
        if not sql_results:
            return {"type": "none", "reason": "No data to visualize"}
        
        # 1. Analyze data structure
        columns = list(sql_results[0].keys()) if sql_results else []
        row_count = len(sql_results)
        
        # 2. Extract entities from query and get their types from KG
        entities_in_query = query.split()
        entity_types = []
        for word in entities_in_query:
            entity_info = self.kg_extractor.get_entity_info(word.capitalize())
            if entity_info:
                entity_types.append(entity_info.get("type", "Unknown"))
        
        # 3. Use Gemini to recommend visualization
        prompt = f"""
        You are a data visualization expert. Recommend the best chart type for the following query and data.
        
        User Query: {query}
        
        Data Structure:
        - Columns: {columns}
        - Row Count: {row_count}
        - Entity Types from Knowledge Graph: {entity_types}
        
        Available Chart Types:
        - bar: For comparing categories
        - line: For trends over time
        - pie: For showing proportions (max 10 categories)
        - scatter: For correlations between two numeric variables
        - table: For detailed data inspection
        - network: For showing relationships between entities
        - map: For geographic data
        
        Output Format (JSON):
        {{
            "type": "chart_type",
            "reason": "Brief explanation",
            "x_axis": "column_name or null",
            "y_axis": "column_name or null",
            "color_by": "column_name or null"
        }}
        
        Return ONLY valid JSON.
        """
        
        response = self.model.generate_content(prompt)
        result_text = response.text.strip()
        
        # Clean markdown
        if result_text.startswith("```json"):
            result_text = result_text.replace("```json", "").replace("```", "").strip()
        
        try:
            recommendation = json.loads(result_text)
            recommendation["data"] = sql_results  # Include data for frontend
            return recommendation
        except json.JSONDecodeError:
            # Fallback to table view
            return {
                "type": "table",
                "reason": "Default table view",
                "data": sql_results
            }
