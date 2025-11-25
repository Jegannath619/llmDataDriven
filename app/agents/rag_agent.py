from vertexai.generative_models import GenerativeModel
from vertexai.language_models import TextEmbeddingModel
from app.tools.vector_db import VectorDBTool
from app.tools.kg_extractor import KnowledgeGraphExtractor
from app.config import settings

class RAGAgent:
    def __init__(self):
        self.model = GenerativeModel("gemini-pro")
        self.embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")
        self.vector_tool = VectorDBTool()
        self.kg_extractor = KnowledgeGraphExtractor()

    async def retrieve_and_answer(self, query: str) -> str:
        # 1. Embed Query
        embeddings = self.embedding_model.get_embeddings([query])
        query_embedding = embeddings[0].values
        
        # 2. Retrieve Documents
        relevant_docs = self.vector_tool.search(query_embedding, num_neighbors=5)
        
        # 3. Query Knowledge Graph for entity relationships
        # Extract potential entities from query
        entities_in_query = query.split()  # Simple tokenization
        kg_context = []
        for word in entities_in_query:
            relationships = self.kg_extractor.query_relationships(word.capitalize())
            if relationships:
                kg_context.extend([f"{r['subject']} {r['predicate']} {r['object']}" for r in relationships])
        
        # 4. Synthesize answer
        context = "\n".join([doc["content"] for doc in relevant_docs])
        kg_info = "\n".join(kg_context) if kg_context else "No relevant knowledge graph data."
        
        prompt = f"""
        Answer the following question using the provided context and knowledge graph.
        
        Context from documents:
        {context}
        
        Knowledge Graph relationships:
        {kg_info}
        
        Question: {query}
        
        Provide a comprehensive answer.
        """
        
        response = self.model.generate_content(prompt)
        return response.text
