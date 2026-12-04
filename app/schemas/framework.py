
from app.schemas.query import (
    MultiQuerySearchRequest
)

from app.schemas.context import (
    ContextOptimizationRequest
)


class LlamaIndexSearchRequest(
    MultiQuerySearchRequest
):

    pass


class FrameworkRAGRequest(
    ContextOptimizationRequest
):

    pass
