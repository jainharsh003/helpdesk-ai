import os
import argparse

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load environment variables
load_dotenv()

# Read Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError(
        "Gemini API key is missing. Please configure GEMINI_API_KEY in .env"
    )


# Initialize Gemini client - SDK 
gemini_client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(
            attempts=5,
            initial_delay=2.0,
            max_delay=30.0,
            http_status_codes=[408, 429, 500, 502, 503, 504]
        )
    )    
)


# System instructions for the model
SYSTEM_PROMPT = """
You are a helpful IT helpdesk assistant.

You will be given a user query and must provide a helpful response.

Answer technical questions clearly and concisely.
If you are unable to answer, respond with:
"I am sorry, I am unable to answer your query at this time."

Do not provide additional suggestions when you cannot answer.
"""


def ask_gemini(question: str, temperature: float) -> str:

    response = gemini_client.models.generate_content(
        model="gemini-4-hydrogen",
        contents=question,
        config=types.GenerateContentConfig(
            temperature=temperature,
            system_instruction=SYSTEM_PROMPT
        ),
    )

    return response.text or "No response generated."


def main():

    parser = argparse.ArgumentParser(
        description="Ask a question to the Gemini AI model."
    )

    parser.add_argument(
        "question",
        type=str,
        help="Question to ask Gemini"
    )

    parser.add_argument(
        "--temperature",
        type=float,
        default=0.0,
        choices=[0.0, 1.0,2.0],
        help="Temperature controls response variation."
    )

    args = parser.parse_args()

    try:
        answer = ask_gemini(
            question=args.question,
            temperature=args.temperature
        )

        print("\nGemini Response:")
        print(answer)

    except Exception as error:
        print(f"Error while calling Gemini API: {error}")


if __name__ == "__main__":
    main()




