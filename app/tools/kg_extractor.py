from typing import List, Dict, Any
import json
import os
from vertexai.generative_models import GenerativeModel

class KnowledgeGraphExtractor:
    def __init__(self):
        self.model = GenerativeModel("gemini-pro")
        self.kg_file = "knowledge_graph.json"
        
        if not os.path.exists(self.kg_file):
            self._initialize_kg()

    def _initialize_kg(self):
        """Initialize empty knowledge graph"""
        kg = {"entities": {}, "triples": []}
        with open(self.kg_file, "w") as f:
            json.dump(kg, f)

    def extract_from_text(self, text: str) -> Dict[str, Any]:
        """
        Extract entities and relationships from unstructured text using Gemini.
        Returns: {"entities": [...], "relationships": [...]}
        """
        prompt = f"""
        You are a knowledge graph extraction expert. Extract entities and relationships from the following text.
        
        Text: {text}
        
        Output Format (JSON):
        {{
            "entities": [
                {{"name": "Entity1", "type": "Person/Organization/Concept/etc"}},
                {{"name": "Entity2", "type": "..."}}
            ],
            "relationships": [
                {{"subject": "Entity1", "predicate": "works_for", "object": "Entity2"}},
                ...
            ]
        }}
        
        Return ONLY valid JSON, no markdown formatting.
        """
        
        response = self.model.generate_content(prompt)
        result_text = response.text.strip()
        
        # Clean up markdown if present
        if result_text.startswith("```json"):
            result_text = result_text.replace("```json", "").replace("```", "").strip()
        
        try:
            extracted = json.loads(result_text)
            self._store_in_kg(extracted)
            return extracted
        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON: {e}")
            return {"entities": [], "relationships": []}

    def _store_in_kg(self, extracted: Dict[str, Any]):
        """Store extracted entities and relationships in the knowledge graph"""
        with open(self.kg_file, "r") as f:
            kg = json.load(f)
        
        # Add entities
        for entity in extracted.get("entities", []):
            entity_name = entity["name"]
            if entity_name not in kg["entities"]:
                kg["entities"][entity_name] = entity
        
        # Add triples
        for rel in extracted.get("relationships", []):
            triple = (rel["subject"], rel["predicate"], rel["object"])
            if triple not in [tuple(t.values()) for t in kg["triples"]]:
                kg["triples"].append(rel)
        
        with open(self.kg_file, "w") as f:
            json.dump(kg, f, indent=2)

    def query_relationships(self, entity: str) -> List[Dict[str, str]]:
        """Query all relationships involving a specific entity"""
        if not os.path.exists(self.kg_file):
            return []
        
        with open(self.kg_file, "r") as f:
            kg = json.load(f)
        
        relationships = []
        for triple in kg["triples"]:
            if triple["subject"] == entity or triple["object"] == entity:
                relationships.append(triple)
        
        return relationships

    def get_entity_info(self, entity_name: str) -> Dict[str, Any]:
        """Get information about a specific entity"""
        if not os.path.exists(self.kg_file):
            return {}
        
        with open(self.kg_file, "r") as f:
            kg = json.load(f)
        
        return kg["entities"].get(entity_name, {})
