
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

with genai.Client(api_key=api_key) as client:

    print("Available Gemini Models:\n")

    for model in client.models.list():

        if "generateContent" in (model.supported_actions or []):
            print(model.name)
