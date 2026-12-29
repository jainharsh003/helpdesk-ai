import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_core.exceptions import OutputParserException
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI


# Load environment variables from the project's .env file
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

PROMPT_PATH = PROJECT_ROOT / "prompts" / "classify.txt"


# Define the exact structure expected from Gemini
class TicketClassification(BaseModel):
    category: Literal["IT", "HR", "Finance","other"]
    priority: Literal["Low", "Medium", "High"]
    summary: str = Field(min_length=1)


class ClassificationError(Exception):
    """Raised when ticket classification cannot be completed."""


def is_rate_limit_error(error: Exception) -> bool:
    """Check whether an exception represents a rate-limit response."""

    status_code = getattr(error, "status_code", None)

    response = getattr(error, "response", None)
    if response is not None:
        status_code = status_code or getattr(response, "status_code", None)

    return (
        status_code == 429
        or "429" in str(error)
        or "rate limit" in str(error).lower()
        or "resource_exhausted" in str(error).lower()
    )


def classify_ticket(title: str, description: str) -> TicketClassification:
    """Classify a ticket using Gemini through LangChain."""

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ClassificationError(
            "Gemini API key is missing. Configure GEMINI_API_KEY in .env."
        )

    if not PROMPT_PATH.exists():
        raise ClassificationError("Classification prompt file was not found.")

    try:
        prompt_text = PROMPT_PATH.read_text(encoding="utf-8")
    except OSError as error:
        raise ClassificationError("Could not read the classification prompt.") from error

    parser = PydanticOutputParser(
        pydantic_object=TicketClassification
    )

    prompt = PromptTemplate(
        template=prompt_text + "\n\n{format_instructions}",
        input_variables=["title", "description"],
        partial_variables={
            "format_instructions": parser.get_format_instructions()
        },
    )

    llm = ChatGoogleGenerativeAI(
        model="gemini-4-hydrogen",
        google_api_key=api_key,
        temperature=0,
        max_retries=0,
    )

    chain = prompt | llm | parser

    # First attempt + one retry for invalid output or rate limits
    for attempt in range(2):
        try:
            return chain.invoke({
                "title": title,
                "description": description,
            })

        except Exception as error:
            should_retry = (
                isinstance(error, OutputParserException)
                or is_rate_limit_error(error)
            )

            if should_retry and attempt == 0:
                continue

            if should_retry:
                raise ClassificationError(
                    "Gemini classification failed after one retry. "
                    "Please try again later."
                ) from error

            raise ClassificationError(
                f"Ticket classification failed: {error}"
            ) from error

    raise ClassificationError("Ticket classification could not be completed.")
