
from llama_index.core.schema import (
    TextNode,
    NodeWithScore,
    QueryBundle
)

from llama_index.core.retrievers import (
    BaseRetriever
)

from app.services.multi_query_service import (
    multi_query_search
)


class EnterpriseRetriever(BaseRetriever):

    def __init__(self, **parameters):

        self.parameters = parameters

        self.last_retrieval = None

        super().__init__()

    def _retrieve(
        self,
        query_bundle: QueryBundle
    ):

        question = query_bundle.query_str

        retrieval = multi_query_search(
            question=question,
            **self.parameters
        )

        self.last_retrieval = retrieval

        nodes = []

        for chunk in retrieval["results"]:

            metadata = {
                "document_id": chunk["document_id"],
                "title": chunk["title"],
                "department": chunk["department"],
                "chunk_number": chunk["chunk_number"],
                "retrieval_data": {
                    key: value
                    for key, value in chunk.items()
                    if key != "content"
                }
            }

            node = TextNode(
                id_=str(chunk["point_id"]),
                text=chunk["content"],
                metadata=metadata
            )

            score = chunk.get("rerank_score")

            if score is None:

                score = chunk.get(
                    "multi_query_score",
                    0.0
                )

            nodes.append(
                NodeWithScore(
                    node=node,
                    score=float(score)
                )
            )

        return nodes


def retrieve_llamaindex_nodes(
    question,
    **parameters
):

    retriever = EnterpriseRetriever(
        **parameters
    )

    nodes = retriever.retrieve(question)

    results = []

    for rank, item in enumerate(
        nodes,
        start=1
    ):

        metadata = item.node.metadata

        results.append({
            "node_id": item.node.node_id,
            "rank": rank,
            "score": item.score,
            "document_id": metadata[
                "document_id"
            ],
            "title": metadata["title"],
            "department": metadata[
                "department"
            ],
            "chunk_number": metadata[
                "chunk_number"
            ],
            "content": item.node.text,
            "retrieval_data": metadata[
                "retrieval_data"
            ]
        })

    return {
        "framework": "llamaindex",
        "question": question,
        "total_nodes": len(results),
        "nodes": results
    }


def convert_nodes_to_chunks(nodes):

    chunks = []

    for node in nodes:

        chunks.append({
            **node["retrieval_data"],
            "point_id": node["node_id"],
            "document_id": node["document_id"],
            "title": node["title"],
            "department": node["department"],
            "chunk_number": node["chunk_number"],
            "content": node["content"]
        })

    return chunks
