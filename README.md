
# Enterprise AI Knowledge & Decision Intelligence System

An enterprise-focused Generative AI platform that enables organizations to retrieve knowledge from internal documents, generate evidence-based answers, automate knowledge-related tasks, and support business decision-making.

## Key Features

### Document Intelligence
- PDF, DOCX and TXT document processing
- Document management and department-based filtering
- Recursive and semantic chunking
- Semantic embeddings and vector indexing

### Advanced RAG Pipeline
- Semantic vector search
- BM25 keyword search
- Hybrid search
- Reciprocal Rank Fusion (RRF)
- Cross-Encoder reranking
- Query rewriting and expansion
- Multi-Query RAG
- Contextual compression
- Token budget optimization
- Source citations
- Answer validation and groundedness evaluation

### AI Agents
- AI tool calling
- Automated knowledge retrieval
- Multi-agent orchestration
- Research Agent
- Analyst Agent
- Reviewer Agent

### Decision Intelligence
- Executive summaries
- Business insights
- Evidence-based recommendations
- Risk identification
- Human review workflow

### Authentication and Security
- JWT authentication
- Role-Based Access Control (RBAC)
- Admin, Analyst and Employee roles
- User management
- Protected API endpoints
- Request size validation

### RAG Evaluation
- Evidence recall
- Chunk precision
- Reciprocal rank
- Answer correctness
- Groundedness evaluation
- Hallucination detection
- Response latency and token usage

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React.js, Vite, CSS |
| Backend | Python 3.13, FastAPI |
| Database | MongoDB Atlas |
| Vector Database | Qdrant |
| LLM | Google Gemini |
| Embeddings | Sentence Transformers |
| Reranking | Cross-Encoder |
| AI Frameworks | LangChain, LlamaIndex |
| Authentication | JWT, RBAC |
| Deployment | Docker, Docker Compose, Nginx |
| API Testing | Swagger UI |

## System Architecture

```mermaid
flowchart TD
    U[User Browser] --> F[React Frontend - Nginx]
    U --> B[FastAPI REST APIs]
    B --> A[JWT and RBAC]
    A --> D[Document Intelligence]
    A --> R[Advanced RAG Pipeline]
    A --> M[Multi-Agent Workflow]
    D --> DB[(MongoDB Atlas)]
    D --> Q[(Qdrant Vector Storage)]
    R --> Q
    R --> G[Gemini API]
    M --> R
    M --> G
    M --> H[Human Review]
```

## RAG Workflow

1. Upload enterprise documents.
2. Extract and clean document content.
3. Split content into meaningful chunks.
4. Generate embeddings.
5. Store embeddings in Qdrant.
6. Transform the user's question.
7. Perform hybrid retrieval.
8. Rerank relevant document chunks.
9. Optimize the retrieved context.
10. Generate an answer using Gemini.
11. Validate citations and groundedness.
12. Return an evidence-based response.

## Multi-Agent Workflow

Research Agent:
Retrieves relevant enterprise knowledge.

Analyst Agent:
Generates structured insights and recommendations.

Reviewer Agent:
Checks factual support and citations.

Human Review:
Reviews recommendations before business decisions are implemented.

## Project Structure

```text
Enterprise-AI-Intelligence/
├── app/
│   ├── core/
│   ├── database/
│   ├── routers/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── frontend/
│   ├── src/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
├── DEPLOYMENT.md
└── README.md
```

## Getting Started

### Prerequisites

- Docker Desktop
- Docker Compose
- MongoDB Atlas account
- Google Gemini API key
- Internet connectivity for AI services and initial model downloads

### Environment Configuration

Create a local `.env` file using `.env.example`.

Configure your MongoDB connection, Gemini credentials and authentication settings.

Never commit real credentials to GitHub.

### Run Using Docker

```bash
docker compose up -d --build
```

### Access the Application

| Service | URL |
|---|---|
| Frontend | http://127.0.0.1:5173 |
| Backend | http://127.0.0.1:8000 |
| Swagger API | http://127.0.0.1:8000/docs |
| Health Check | http://127.0.0.1:8000/health |

Create an administrator account using the project's admin initialization script if required.

Upload sample documents and index them before using the knowledge chat.

### Stop the Application

```bash
docker compose down
```

## Docker Persistence

Docker named volumes preserve Qdrant vector data and downloaded AI models across container restarts.

MongoDB Atlas stores application data externally.

## Testing

The application has been tested locally for:

- Authentication
- Dashboard
- Document management
- AI knowledge chat
- AI agents
- Decision intelligence
- RAG evaluation
- User management
- Docker data persistence

## Use Cases

- Enterprise knowledge assistants
- HR policy question answering
- IT helpdesk assistance
- Internal document search
- Business performance analysis
- Decision support systems

## Current Status

The application is implemented and tested in a local Docker environment.

Public cloud deployment and production security hardening are planned.

## Limitations

- AI-generated responses may contain errors.
- Automated validation does not guarantee factual accuracy.
- Business recommendations require human review.
- Scanned documents may require additional OCR support.
- Large-scale concurrency and production load testing remain future work.

## Future Enhancements

- Cloud deployment
- CI/CD automation
- Centralized monitoring
- Distributed vector database
- Advanced caching
- Enterprise single sign-on
- Production load testing
