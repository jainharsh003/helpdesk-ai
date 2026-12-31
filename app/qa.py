
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from ingest import create_vector_store


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROMPT_PATH = PROJECT_ROOT / "prompts" / "ask.txt"

TOP_K = 3
UNKNOWN_ANSWER = "I don't know"


class AskError(Exception):
    """Raised when the RAG question-answering process fails."""


def answer_question(question: str) -> dict:
    """Answer a question using the persistent helpdesk knowledge base."""

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    try:
        load_dotenv(PROJECT_ROOT / ".env")

        # Retrieve the three most relevant chunks from the Day 6 store.
        vector_store = create_vector_store()
        documents = vector_store.similarity_search(
            question,
            k=TOP_K,
        )

        # No retrieved documents means there is no context to answer from.
        if not documents:
            return {
                "answer": UNKNOWN_ANSWER,
                "sources": [],
            }

        # Read the dedicated QA prompt.
        prompt_text = PROMPT_PATH.read_text(encoding="utf-8")

        context = "\n\n".join(
            document.page_content for document in documents
        )

        # Extract unique source filenames from retrieved document metadata.
        sources = list(
            dict.fromkeys(
                Path(str(document.metadata["source"])).name
                for document in documents
                if document.metadata.get("source")
            )
        )

        if not sources:
            return {
                "answer": UNKNOWN_ANSWER,
                "sources": [],
            }

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise AskError("GEMINI_API_KEY is not configured.")

        prompt = PromptTemplate.from_template(prompt_text)

        model = ChatGoogleGenerativeAI(
            model="gemini-4-hydrogen",
            google_api_key=api_key,
            temperature=0,
            max_retries=0,
        )

        chain = prompt | model | StrOutputParser()

        answer = chain.invoke(
            {
                "context": context,
                "question": question,
            }
        ).strip()

        if not answer or answer.casefold() == UNKNOWN_ANSWER.casefold():
            return {
                "answer": UNKNOWN_ANSWER,
                "sources": [],
            }

        return {
            "answer": answer,
            "sources": sources,
        }

    except AskError:
        raise
    except Exception as exc:
        raise AskError("Question answering failed.") from exc
