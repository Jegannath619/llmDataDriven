# LLM Data-Driven Analysis System

Industry-grade, end-to-end data analysis solution, leveraging Google ADK and Google Cloud Platform.

## Features

- **Multi-Agent Architecture**: Router, SQL, RAG, and Analyst agents
- **Advanced SQL Generation**: RAG-augmented, CoT reasoning, self-correction
- **Knowledge Graph**: Entity extraction and relationship-based retrieval
- **Supervised Fine-Tuning**: Domain adaptation pipeline
- **RLHF**: Preference optimization for continuous improvement
- **Smart Visualization**: KG-based chart recommendations

## Quick Start

### Prerequisites

- Python 3.9+
- Google Cloud Project with Vertex AI and BigQuery enabled
- Service Account with appropriate permissions

### Installation

```bash
# Clone the repository
cd llmDataDriven

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your GCP credentials
```

### Setup Infrastructure

```bash
cd infra
terraform init
terraform apply
```

### Run Backend

```bash
# From project root
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Run Frontend

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
.
├── app/                    # Backend Application
│   ├── agents/             # Multi-Agent System
│   │   ├── router.py       # Intent classification & routing
│   │   ├── sql_agent.py    # SQL generation & execution
│   │   ├── rag_agent.py    # Knowledge retrieval
│   │   └── analyst.py      # Synthesis & visualization
│   ├── tools/              # Specialized Tools
│   │   ├── bigquery.py
│   │   ├── vector_db.py
│   │   ├── schema_enricher.py
│   │   ├── sql_template_retriever.py
│   │   ├── domain_knowledge_tool.py
│   │   ├── kg_extractor.py
│   │   └── visualization_recommender.py
│   ├── models/             # Data Models
│   ├── main.py             # FastAPI app
│   └── config.py           # Configuration
├── scripts/                # Utility Scripts
│   ├── prepare_tuning_data.py
│   ├── train_model.py
│   ├── prepare_preference_data.py
│   ├── train_dpo_model.py
│   └── extract_kg.py
├── frontend/               # Next.js UI
├── infra/                  # Terraform IaC
└── requirements.txt
```

## API Endpoints

- `GET /health` - Health check
- `POST /query` - Process user query
- `POST /feedback` - Submit feedback for RLHF

## Training Pipeline

### Supervised Fine-Tuning

```bash
# Prepare training data
python scripts/prepare_tuning_data.py

# Submit tuning job
python scripts/train_model.py

# Update .env with TUNED_MODEL_ENDPOINT
```

### RLHF (Preference Optimization)

```bash
# Prepare preference pairs
python scripts/prepare_preference_data.py

# Train DPO model
python scripts/train_dpo_model.py
```

## Knowledge Graph Extraction

```bash
# Extract KG from documents
python scripts/extract_kg.py
```

## Documentation

See `walkthrough.md` for detailed setup and testing instructions.

## License

MIT
