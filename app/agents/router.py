from typing import Dict, Any
import vertexai
from vertexai.generative_models import GenerativeModel, FunctionDeclaration, Tool
from app.config import settings
from app.agents.sql_agent import SQLAgent
from app.agents.rag_agent import RAGAgent
from app.agents.analyst import AnalystAgent

class RouterAgent:
    def __init__(self):
        vertexai.init(project=settings.PROJECT_ID, location=settings.LOCATION)
        self.model = GenerativeModel("gemini-pro")
        self.analyst = AnalystAgent()

    async def route_and_execute(self, query: str) -> Dict[str, Any]:
        # Simple routing logic based on keywords or LLM classification
        # For a more robust solution, we would use a classification prompt
        
        prompt = f"""
        Classify the following user query into one of these categories:
        - SQL_ANALYSIS: Questions about structured data, numbers, statistics from the database.
        - KNOWLEDGE_SEARCH: Questions about policies, documents, unstructured text.
        - GENERAL_CHAT: Greetings, general questions not related to data.
        
        Query: {query}
        
        Category:
        """
        
        response = self.model.generate_content(prompt)
        category = response.text.strip()
        
        if "SQL_ANALYSIS" in category:
            sql_agent = SQLAgent()
            sql_result = await sql_agent.generate_and_execute(query)
            analyst_result = await self.analyst.synthesize(sql_result, query)
            return {"response": analyst_result, "source": "sql", "metadata": {"raw": sql_result}}
        elif "KNOWLEDGE_SEARCH" in category:
            rag_agent = RAGAgent()
            raw_result = await rag_agent.retrieve_and_answer(query)
            # RAG agent already synthesizes, but analyst can polish
            return {"response": raw_result, "source": "rag"}
        else:
            return {"response": "I can help you with data analysis or searching our knowledge base. Please ask a specific question.", "source": "general"}
