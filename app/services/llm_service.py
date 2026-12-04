
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.1-flash-lite"
)


def generate_ai_response(
    question: str,
    system_instruction=None,
    max_output_tokens=None
):

    if not GEMINI_API_KEY:

        raise ValueError(
            "Gemini API key is missing"
        )

    config_parameters = {
        "temperature": 0.2,
        "system_instruction": system_instruction
    }

    if max_output_tokens is not None:

        config_parameters[
            "max_output_tokens"
        ] = max_output_tokens

    config = types.GenerateContentConfig(
        **config_parameters
    )

    with genai.Client(
        api_key=GEMINI_API_KEY
    ) as client:

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=question,
            config=config
        )

        if not response.text:

            raise ValueError(
                "AI returned no readable response"
            )

        usage = response.usage_metadata

        return {
            "answer": response.text,
            "model": GEMINI_MODEL,
            "usage": {
                "prompt_tokens": getattr(
                    usage,
                    "prompt_token_count",
                    None
                ),
                "output_tokens": getattr(
                    usage,
                    "candidates_token_count",
                    None
                ),
                "thinking_tokens": getattr(
                    usage,
                    "thoughts_token_count",
                    None
                ),
                "total_tokens": getattr(
                    usage,
                    "total_token_count",
                    None
                )
            }
        }
