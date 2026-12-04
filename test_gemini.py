import os
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

models = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.8-flash"
]

with genai.Client(api_key=api_key) as client:

    for model in models:

        print(f"\nTesting model: {model}")

        try:

            response = client.models.generate_content(
                model=model,
                contents="Explain Python in one sentence."
            )

            if response.text:
                print("SUCCESS")
                print(response.text)
                print(f"\nWorking model: {model}")
                break

            print("No text returned")

        except errors.APIError as error:

            print(f"FAILED: {error.code}")
            print(f"Reason: {error.message}")

            if error.code == 429:
                print("Quota or rate limit reached.")
                break

        except Exception as error:

            print(type(error).__name__)
            break