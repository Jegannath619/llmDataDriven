from vertexai.generative_models import GenerativeModel
from vertexai.language_models import TextEmbeddingModel
from app.tools.bigquery import BigQueryTool
from app.tools.schema_enricher import SchemaEnricher
from app.tools.vector_db import VectorDBTool
from app.tools.sql_template_retriever import SQLTemplateRetriever
from app.tools.domain_knowledge_tool import DomainKnowledgeTool
from app.config import settings

class SQLAgent:
    def __init__(self):
        # Use tuned model if available, otherwise default to base model
        model_name = settings.TUNED_MODEL_ENDPOINT if settings.TUNED_MODEL_ENDPOINT else "gemini-pro"
        self.model = GenerativeModel(model_name)
        self.embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")
        self.bq_tool = BigQueryTool()
        self.schema_enricher = SchemaEnricher()
        self.vector_tool = VectorDBTool()
        self.template_retriever = SQLTemplateRetriever()
        self.domain_tool = DomainKnowledgeTool()

    async def generate_and_execute(self, query: str) -> str:
        # 1. Retrieve Relevant Schema Elements (Vectorization & Retrieval)
        # Instead of hardcoding a table, we search for relevant tables based on the query
        schema_context = self.schema_enricher.search_relevant_tables(query)
        
        # 2. Retrieve Domain Context (RAG)
        embeddings = self.embedding_model.get_embeddings([query])
        query_embedding = embeddings[0].values
        relevant_docs = self.vector_tool.search(query_embedding, num_neighbors=3)
        domain_context = "\n".join([f"- {doc['content']}" for doc in relevant_docs])
        
        # 3. Retrieve SQL Templates (Few-Shot)
        sql_templates = self.template_retriever.retrieve_similar_templates(query)

        # 4. Retrieve Domain Knowledge (Expert Rules)
        domain_knowledge = self.domain_tool.retrieve_domain_knowledge(query)
        
        # 5. Generate SQL with Chain-of-Thought
        prompt = f"""
        You are a BigQuery expert. Convert the following natural language query into a valid BigQuery SQL query.
        
        Schema:
        {schema_context}
        
        Domain Knowledge & Business Rules:
        {domain_context}
        
        Expert Domain Standards:
        {domain_knowledge}
        
        Similar Verified SQL Examples:
        {sql_templates}
        
        User Query: {query}
        
        Instructions:
        1. Think step-by-step. Explain your reasoning for selecting tables, columns, and filters.
        2. Write the SQL query inside a markdown block ```sql ... ```.
        """
        
        max_retries = 3
        current_prompt = prompt
        
        for attempt in range(max_retries):
            response = self.model.generate_content(current_prompt)
            generated_text = response.text
            
            # Extract SQL from markdown
            import re
            match = re.search(r"```sql\n(.*?)\n```", generated_text, re.DOTALL)
            if match:
                sql_query = match.group(1).strip()
            else:
                # Fallback if no markdown found, assume whole text is SQL (risky but handles edge cases)
                sql_query = generated_text.strip().replace("```sql", "").replace("```", "")

            # 6. Execute with Self-Correction
            try:
                results = self.bq_tool.execute_query(sql_query)
                return f"Reasoning:\n{generated_text}\n\nExecuted SQL: {sql_query}\n\nResults: {results}"
            except Exception as e:
                error_msg = str(e)
                print(f"Attempt {attempt + 1} failed: {error_msg}")
                if attempt < max_retries - 1:
                    # Feed error back to model
                    current_prompt += f"\n\nThe previous SQL failed with this error: {error_msg}\nPlease correct the SQL and provide the new query."
                else:
                    return f"Failed to generate valid SQL after {max_retries} attempts.\nLast Error: {error_msg}\nLast Query: {sql_query}"
