
from contextlib import asynccontextmanager

from fastapi import (
    FastAPI,
    Depends,
    Request
)

from fastapi.middleware.cors import (
    CORSMiddleware
)

from fastapi.responses import JSONResponse

from app.database.connection import (
    check_database_connection
)

from app.database.vector_connection import (
    initialize_vector_database,
    close_vector_database
)

from app.services.auth_service import (
    initialize_auth_database
)

from app.core.dependencies import (
    get_current_user,
    require_analyst,
    enforce_document_permissions,
    enforce_vector_permissions,
    enforce_agent_permissions
)

from app.routers.documents import (
    router as document_router
)

from app.routers.uploads import (
    router as upload_router
)

from app.routers.processing import (
    router as processing_router
)

from app.routers.ai import (
    router as ai_router
)

from app.routers.embeddings import (
    router as embedding_router
)

from app.routers.vectors import (
    router as vector_router
)

from app.routers.rag import (
    router as rag_router
)

from app.routers.hybrid import (
    router as hybrid_router
)

from app.routers.rerank import (
    router as rerank_router
)

from app.routers.query import (
    router as query_router
)

from app.routers.context import (
    router as context_router
)

from app.routers.validation import (
    router as validation_router
)

from app.routers.evaluation import (
    router as evaluation_router
)

from app.routers.framework import (
    router as framework_router
)

from app.routers.agents import (
    router as agent_router
)

from app.routers.auth import (
    router as auth_router
)

from app.routers.users import (
    router as user_router
)


@asynccontextmanager
async def lifespan(app: FastAPI):

    try:

        print(
            check_database_connection()
        )

        print(
            initialize_vector_database()
        )

        print(
            initialize_auth_database()
        )

        yield

    finally:

        close_vector_database()


app = FastAPI(
    title="Enterprise AI Knowledge Platform",
    description=(
        "Enterprise AI Knowledge and "
        "Decision Intelligence System"
    ),
    version="2.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS"
    ],
    allow_headers=[
        "Authorization",
        "Content-Type"
    ]
)


MAX_REQUEST_SIZE = 6 * 1024 * 1024


@app.middleware("http")
async def security_middleware(
    request: Request,
    call_next
):

    content_length = request.headers.get(
        "content-length"
    )

    if content_length:

        try:

            size = int(content_length)

        except ValueError:

            return JSONResponse(
                status_code=400,
                content={
                    "detail": "Invalid Content-Length"
                }
            )

        if size < 0:

            return JSONResponse(
                status_code=400,
                content={
                    "detail": "Invalid request size"
                }
            )

        if size > MAX_REQUEST_SIZE:

            return JSONResponse(
                status_code=413,
                content={
                    "detail": "Request too large"
                }
            )

    response = await call_next(request)

    response.headers[
        "X-Content-Type-Options"
    ] = "nosniff"

    response.headers[
        "X-Frame-Options"
    ] = "DENY"

    response.headers[
        "Referrer-Policy"
    ] = "no-referrer"

    response.headers[
        "Cache-Control"
    ] = "no-store"

    return response


@app.get("/")
def home():

    return {
        "message": (
            "Welcome to Enterprise AI "
            "Knowledge Platform"
        ),
        "status": "Application is running",
        "version": "2.0.0"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "Enterprise AI Intelligence"
    }


@app.get("/dashboard")
def dashboard_api(
    current_user=Depends(
        get_current_user
    )
):

    from app.services.agent_tools import (
        get_knowledge_statistics
    )

    return {
        "user": current_user,
        "statistics": get_knowledge_statistics(),
        "features": {
            "knowledge_chat": True,
            "document_management": (
                current_user["role"]
                in {"admin", "analyst"}
            ),
            "ai_agents": True,
            "decision_intelligence": (
                current_user["role"]
                in {"admin", "analyst"}
            ),
            "rag_evaluation": (
                current_user["role"]
                in {"admin", "analyst"}
            ),
            "user_management": (
                current_user["role"] == "admin"
            )
        }
    }


# PUBLIC AUTHENTICATION ROUTES

app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"]
)


# ADMIN USER MANAGEMENT

app.include_router(
    user_router,
    prefix="/users",
    tags=["User Management"]
)


# DOCUMENT MANAGEMENT

app.include_router(
    document_router,
    prefix="/documents",
    tags=["Documents"],
    dependencies=[
        Depends(
            enforce_document_permissions
        )
    ]
)

app.include_router(
    upload_router,
    prefix="/upload",
    tags=["File Upload"],
    dependencies=[
        Depends(require_analyst)
    ]
)

app.include_router(
    processing_router,
    prefix="/process",
    tags=["Document Processing"],
    dependencies=[
        Depends(require_analyst)
    ]
)


# AUTHENTICATED AI ROUTES

app.include_router(
    ai_router,
    prefix="/ai",
    tags=["Artificial Intelligence"],
    dependencies=[
        Depends(get_current_user)
    ]
)

app.include_router(
    embedding_router,
    prefix="/embeddings",
    tags=["Embeddings and Semantic Search"],
    dependencies=[
        Depends(get_current_user)
    ]
)

app.include_router(
    vector_router,
    prefix="/vectors",
    tags=["Vector Database"],
    dependencies=[
        Depends(
            enforce_vector_permissions
        )
    ]
)

app.include_router(
    rag_router,
    prefix="/rag",
    tags=["Retrieval-Augmented Generation"],
    dependencies=[
        Depends(get_current_user)
    ]
)

app.include_router(
    hybrid_router,
    prefix="/hybrid",
    tags=["Hybrid Search and Advanced RAG"],
    dependencies=[
        Depends(get_current_user)
    ]
)

app.include_router(
    rerank_router,
    prefix="/rerank",
    tags=["Cross-Encoder Reranking"],
    dependencies=[
        Depends(get_current_user)
    ]
)

app.include_router(
    query_router,
    prefix="/query",
    tags=["Query Transformation and Multi-Query RAG"],
    dependencies=[
        Depends(get_current_user)
    ]
)

app.include_router(
    context_router,
    prefix="/context",
    tags=["Context Optimization and Token Management"],
    dependencies=[
        Depends(get_current_user)
    ]
)

app.include_router(
    validation_router,
    prefix="/validation",
    tags=["Citation and Answer Validation"],
    dependencies=[
        Depends(require_analyst)
    ]
)

app.include_router(
    evaluation_router,
    prefix="/evaluation",
    tags=["RAG Evaluation"],
    dependencies=[
        Depends(require_analyst)
    ]
)

app.include_router(
    framework_router,
    prefix="/framework",
    tags=["LangChain and LlamaIndex"],
    dependencies=[
        Depends(get_current_user)
    ]
)

app.include_router(
    agent_router,
    prefix="/agents",
    tags=["AI Agents and Decision Intelligence"],
    dependencies=[
        Depends(
            enforce_agent_permissions
        )
    ]
)
