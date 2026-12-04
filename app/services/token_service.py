
import logging

from google import genai

from app.services.llm_service import (
    GEMINI_API_KEY,
    GEMINI_MODEL
)


logger = logging.getLogger(__name__)


def estimate_tokens(text):

    if not text:
        return 0

    return len(text.encode("utf-8"))


def count_tokens(
    text,
    use_exact_count=False
):

    if not text:

        return {
            "tokens": 0,
            "method": "empty",
            "exact": True
        }

    if use_exact_count and GEMINI_API_KEY:

        try:

            with genai.Client(
                api_key=GEMINI_API_KEY
            ) as client:

                response = client.models.count_tokens(
                    model=GEMINI_MODEL,
                    contents=text
                )

                if response.total_tokens is not None:

                    return {
                        "tokens": response.total_tokens,
                        "method": "gemini_count_tokens",
                        "exact": True
                    }

        except Exception as error:

            logger.warning(
                "Token counting fallback: %s",
                type(error).__name__
            )

    return {
        "tokens": estimate_tokens(text),
        "method": "conservative_utf8_estimate",
        "exact": False
    }


def calculate_input_budget(
    total_budget,
    reserved_output_tokens,
    safety_margin=128
):

    input_budget = (
        total_budget
        - reserved_output_tokens
        - safety_margin
    )

    if input_budget <= 0:

        raise ValueError(
            "Token budget is insufficient"
        )

    return input_budget
