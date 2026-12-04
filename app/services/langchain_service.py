
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

from app.services.llm_service import (
    generate_ai_response
)

from app.services.optimized_rag_service import (
    retrieve_optimized_context
)

from app.services.validation_service import (
    validate_answer
)

from app.services.rag_service import (
    RAG_SYSTEM_PROMPT,
    NO_ANSWER
)

from app.services.validated_rag_service import (
    UNVERIFIED_ANSWER
)


def create_langchain_prompt():

    return ChatPromptTemplate.from_messages([
        (
            "system",
            RAG_SYSTEM_PROMPT
        ),
        (
            "human",
            """
Company document context:

{context}

Employee question:

{question}

Answer using only the supplied context.
Include supporting source citations.
"""
        )
    ])


def retrieve_context_step(data):

    question = data["question"]

    parameters = data["parameters"]

    retrieval = retrieve_optimized_context(
        question=question,
        **parameters
    )

    return {
        **data,
        "retrieval": retrieval,
        "sources": retrieval[
            "optimization"
        ]["sources"]
    }


def generate_answer_step(data):

    import json

    sources = data["sources"]

    if not sources:

        return {
            **data,
            "generated_answer": NO_ANSWER,
            "model": None,
            "usage": None
        }

    context = [
        {
            "source_number": source[
                "source_number"
            ],
            "title": source["title"],
            "department": source["department"],
            "content": source["content"]
        }
        for source in sources
    ]

    prompt = create_langchain_prompt()

    messages = prompt.format_messages(
        question=data["question"],
        context=json.dumps(
            context,
            ensure_ascii=False,
            indent=2
        )
    )

    system_message = messages[0].content

    human_message = messages[1].content

    from app.services.token_service import count_tokens

    input_budget = data["retrieval"][
        "optimization"
    ]["input_token_budget"]

    prompt_count = count_tokens(
        system_message + "\n" + human_message
    )

    if prompt_count["tokens"] > input_budget:

        return {
            **data,
            "generated_answer": NO_ANSWER,
            "model": None,
            "usage": None,
            "budget_blocked": True
        }

    result = generate_ai_response(
        question=human_message,
        system_instruction=system_message,
        max_output_tokens=data["parameters"].get(
            "reserved_output_tokens",
            1024
        )
    )

    return {
        **data,
        "generated_answer": result["answer"],
        "model": result["model"],
        "usage": result.get("usage")
    }


def validate_answer_step(data):

    validation = validate_answer(
        question=data["question"],
        answer=data["generated_answer"],
        sources=data["sources"]
    )

    if validation["is_valid"]:

        answer = data["generated_answer"]

        answer_status = "verified"

    elif data.get("budget_blocked"):

        answer = UNVERIFIED_ANSWER

        answer_status = "budget_exceeded"

    elif validation[
        "validation_status"
    ] == "abstained":

        answer = NO_ANSWER

        answer_status = "information_unavailable"

    else:

        answer = UNVERIFIED_ANSWER

        answer_status = "verification_failed"

    return {
        "framework": "langchain",
        "question": data["question"],
        "answer": answer,
        "answer_status": answer_status,
        "model": data["model"],
        "total_sources": len(data["sources"]),
        "sources": data["sources"],
        "validation": validation,
        "usage": data["usage"],
        "optimization": data["retrieval"][
            "optimization"
        ],
        "pipeline": [
            "context_retrieval",
            "prompt_generation",
            "gemini_generation",
            "answer_validation"
        ]
    }


def create_langchain_pipeline():

    chain = (
        RunnableLambda(retrieve_context_step)
        | RunnableLambda(generate_answer_step)
        | RunnableLambda(validate_answer_step)
    )

    return chain


def generate_langchain_answer(
    question,
    **parameters
):

    chain = create_langchain_pipeline()

    return chain.invoke({
        "question": question,
        "parameters": parameters
    })
