
from langchain_core.runnables import RunnableLambda

from app.services.llamaindex_service import (
    retrieve_llamaindex_nodes,
    convert_nodes_to_chunks
)

from app.services.langchain_service import (
    generate_answer_step,
    validate_answer_step
)

from app.services.context_service import (
    optimize_context
)


CONTEXT_PARAMETERS = {
    "total_token_budget",
    "reserved_output_tokens",
    "min_sentence_score",
    "max_sentences",
    "neighbor_window",
    "enable_compression",
    "use_exact_count"
}


def separate_parameters(parameters):

    retrieval_parameters = {}

    context_parameters = {}

    for key, value in parameters.items():

        if key in CONTEXT_PARAMETERS:

            context_parameters[key] = value

        else:

            retrieval_parameters[key] = value

    return (
        retrieval_parameters,
        context_parameters
    )


def llamaindex_retrieval_step(data):

    question = data["question"]

    retrieval_parameters, context_parameters = (
        separate_parameters(
            data["parameters"]
        )
    )

    retrieval = retrieve_llamaindex_nodes(
        question=question,
        **retrieval_parameters
    )

    chunks = convert_nodes_to_chunks(
        retrieval["nodes"]
    )

    optimization = optimize_context(
        question=question,
        chunks=chunks,
        **context_parameters
    )

    return {
        **data,
        "retrieval": {
            "optimization": optimization
        },
        "sources": optimization["sources"],
        "total_nodes": retrieval["total_nodes"]
    }


def framework_response_step(data):

    result = validate_answer_step(data)

    return {
        **result,
        "framework": "langchain_llamaindex",
        "total_retrieved_nodes": data[
            "total_nodes"
        ],
        "pipeline": [
            "llamaindex_retrieval",
            "context_optimization",
            "langchain_prompt",
            "gemini_generation",
            "answer_validation"
        ]
    }


def create_combined_pipeline():

    chain = (
        RunnableLambda(
            llamaindex_retrieval_step
        )
        | RunnableLambda(
            generate_answer_step
        )
        | RunnableLambda(
            framework_response_step
        )
    )

    return chain


def generate_combined_answer(
    question,
    **parameters
):

    chain = create_combined_pipeline()

    return chain.invoke({
        "question": question,
        "parameters": parameters
    })
